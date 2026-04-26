import frappe
import requests
import xml.etree.ElementTree as ET
from frappe.utils import nowdate

def run_legislative_monitor():
    """Denný job na sledovanie legislatívy."""
    settings = frappe.get_doc("Legislative Settings", "Legislative Settings")
    
    if not settings.enable_monitoring:
        frappe.log_error("Legislative Monitor je vypnutý v nastaveniach.", "Legislative Monitor")
        return

    rss_url = settings.rss_url
    if not rss_url:
        return
        
    try:
        response = requests.get(rss_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        response.raise_for_status()
        content = response.text
        
        # Ochrana: ak to nie je XML, ale HTML (napr. Slov-Lex blokuje priamy RSS prístup)
        if content.strip().startswith("<!doctype html>") or content.strip().startswith("<html"):
            frappe.log_error("Zdrojová URL nevrátila platný RSS/XML formát (pravdepodobne ochrana proti botom).", "Legislative Monitor")
            return
            
        root = ET.fromstring(content)
        
        # Získanie sledovaných slov
        keywords_docs = frappe.get_all("Legislative Keyword", fields=["name", "keyword_name", "keywords", "module_name"])
        
        # Predpokladaný štandardný RSS/Atom formát (channel/item alebo feed/entry)
        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        
        for item in items:
            title = item.find("title").text if item.find("title") is not None else ""
            link = item.find("link").text if item.find("link") is not None else ""
            # Niekedy je link ako atribút (Atom format)
            if not link and item.find("{http://www.w3.org/2005/Atom}link") is not None:
                link = item.find("{http://www.w3.org/2005/Atom}link").get("href")
                
            description = item.find("description").text if item.find("description") is not None else ""
            
            full_text = f"{title} {description}".lower()
            
            for k_doc in keywords_docs:
                words = [w.strip().lower() for w in k_doc.keywords.split(",") if w.strip()]
                matched = [w for w in words if w in full_text]
                
                if matched:
                    # Skontrolovať, či už upozornenie neexistuje
                    existing = frappe.get_all("Legislative Alert", filters={"link": link, "keyword_ref": k_doc.name})
                    if not existing:
                        alert = frappe.get_doc({
                            "doctype": "Legislative Alert",
                            "title": title[:140],
                            "link": link,
                            "published_date": nowdate(),
                            "matched_keywords": ", ".join(matched),
                            "keyword_ref": k_doc.name,
                            "status": "Nové"
                        })
                        alert.insert(ignore_permissions=True)
                        frappe.db.commit()
                        
    except Exception as e:
        frappe.log_error(f"Chyba pri sťahovaní legislatívy: {str(e)}", "Legislative Monitor")
