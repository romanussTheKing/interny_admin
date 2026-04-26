import frappe

def create_doctypes():
    frappe.flags.in_install = True
    
    # 1. Legislative Keyword
    if not frappe.db.exists("DocType", "Legislative Keyword"):
        doc = frappe.get_doc({
            "doctype": "DocType",
            "module": "Interny Admin",
            "custom": 0,
            "name": "Legislative Keyword",
            "is_submittable": 0,
            "fields": [
                {"fieldname": "keyword_name", "label": "Názov (napr. OOPP)", "fieldtype": "Data", "reqd": 1},
                {"fieldname": "keywords", "label": "Kľúčové slová", "fieldtype": "Text", "reqd": 1, "description": "Slová oddelené čiarkou, napr. ochranné pracovné prostriedky, oopp"},
                {"fieldname": "module_name", "label": "Priradený Modul", "fieldtype": "Data", "description": "Napr. evidencia_oopp"}
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1}],
            "autoname": "field:keyword_name"
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        print("Created DocType: Legislative Keyword")

    # 2. Legislative Alert
    if not frappe.db.exists("DocType", "Legislative Alert"):
        doc = frappe.get_doc({
            "doctype": "DocType",
            "module": "Interny Admin",
            "custom": 0,
            "name": "Legislative Alert",
            "is_submittable": 0,
            "fields": [
                {"fieldname": "title", "label": "Názov predpisu", "fieldtype": "Data", "reqd": 1},
                {"fieldname": "link", "label": "Odkaz (URL)", "fieldtype": "Data", "options": "URL"},
                {"fieldname": "published_date", "label": "Dátum zverejnenia", "fieldtype": "Date"},
                {"fieldname": "matched_keywords", "label": "Zhodné slová", "fieldtype": "Data"},
                {"fieldname": "keyword_ref", "label": "Zdrojové pravidlo", "fieldtype": "Link", "options": "Legislative Keyword"},
                {"fieldname": "status", "label": "Stav", "fieldtype": "Select", "options": "Nové\nSpracované\nIgnorované", "default": "Nové"}
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1}],
            "autoname": "format:LA-{YYYY}-{MM}-{####}"
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        print("Created DocType: Legislative Alert")

    # 3. Legislative Settings (Single)
    if not frappe.db.exists("DocType", "Legislative Settings"):
        doc = frappe.get_doc({
            "doctype": "DocType",
            "module": "Interny Admin",
            "custom": 0,
            "name": "Legislative Settings",
            "issingle": 1,
            "fields": [
                {"fieldname": "enable_monitoring", "label": "Aktivovať sledovanie", "fieldtype": "Check", "default": 0},
                {"fieldname": "rss_url", "label": "URL adresa RSS kanála", "fieldtype": "Data", "options": "URL", "default": "https://www.slov-lex.sk/ezbierka/rss"}
            ],
            "permissions": [{"role": "System Manager", "read": 1, "write": 1, "create": 1}]
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        print("Created DocType: Legislative Settings")
