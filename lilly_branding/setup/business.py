"""Lilly business tailoring (BUSINESS-TAILORING steps 1+2). All functions are idempotent."""

import json

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

SUPPORT = "support@lilly.lk"
LOGO_PNG = "/assets/lilly_branding/images/lilly-logo-400.png"

ROLES = [
	"Lilly Owner", "Lilly Manager", "Lilly Studio Staff",
	"Lilly Production Staff", "Lilly Accounts", "Lilly Subcontract Coordinator",
]

ORDER_TYPES = "Ready-to-Wear\nBatik Saree\nBridal\nBespoke\nAlteration"


def roles():
	for r in ROLES:
		if not frappe.db.exists("Role", r):
			frappe.get_doc({"doctype": "Role", "role_name": r, "desk_access": 1}).insert(ignore_permissions=True)


def custom_fields():
	order_type = {"fieldname": "order_type_lilly", "label": "Order Type", "fieldtype": "Select", "options": ORDER_TYPES}
	ms = {"fieldname": "measurement_sheet", "label": "Measurement Sheet", "fieldtype": "Link", "options": "Measurement Sheet"}
	fields = {
		"Sales Order": [
			dict(order_type, insert_after="order_type"),
			dict(ms, insert_after="order_type_lilly"),
			{"fieldname": "event_date", "label": "Event Date", "fieldtype": "Date", "insert_after": "measurement_sheet"},
			{"fieldname": "ghl_contact_ref", "label": "GHL Contact Ref", "fieldtype": "Data", "insert_after": "event_date"},
			{"fieldname": "design_notes", "label": "Design Notes", "fieldtype": "Text Editor", "insert_after": "ghl_contact_ref"},
		],
		"Quotation": [dict(order_type, insert_after="order_type")],
		"Work Order": [
			dict(order_type, insert_after="production_item"),
			dict(ms, insert_after="order_type_lilly"),
			{"fieldname": "artisan_notes", "label": "Artisan Notes", "fieldtype": "Small Text", "insert_after": "measurement_sheet"},
			{"fieldname": "dye_colour_notes", "label": "Dye Colour Notes", "fieldtype": "Small Text", "insert_after": "artisan_notes"},
		],
		"Job Card": [
			{"fieldname": "dye_lot", "label": "Dye Lot", "fieldtype": "Data", "insert_after": "operation"},
			{"fieldname": "wax_pattern_ref", "label": "Wax Pattern Ref", "fieldtype": "Data", "insert_after": "dye_lot"},
		],
		"Serial No": [
			{"fieldname": "piece_photo", "label": "Piece Photo", "fieldtype": "Attach Image", "insert_after": "item_code"},
			{"fieldname": "dye_lot", "label": "Dye Lot", "fieldtype": "Data", "insert_after": "piece_photo"},
		],
		"Item": [{"fieldname": "handmade_unique", "label": "Handmade / Unique Piece", "fieldtype": "Check", "insert_after": "is_stock_item"}],
		"Employee": [{"fieldname": "piece_rate_worker", "label": "Piece-rate Worker", "fieldtype": "Check", "insert_after": "employment_type"}],
	}
	# Quotation 'order_type' is a standard field; anchors that do not exist fall back to end of section
	create_custom_fields(fields, update=True)


def letter_head():
	content = (
		'<div style="text-align:left;border-bottom:1px solid #E8DDD3;padding-bottom:8px">'
		f'<img src="{LOGO_PNG}" style="height:56px" alt="Lilly"></div>'
	)
	footer = (
		'<div style="text-align:center;font-size:10px;color:#5A5A5A;border-top:1px solid #E8DDD3;padding-top:6px">'
		f'Lilly &middot; Sri Lanka &middot; {SUPPORT}</div>'
	)
	values = {"source": "HTML", "content": content, "footer_source": "HTML", "footer": footer, "is_default": 1}
	if frappe.db.exists("Letter Head", "Lilly"):
		doc = frappe.get_doc("Letter Head", "Lilly")
		doc.update(values)
		doc.save(ignore_permissions=True)
	else:
		frappe.get_doc(dict(doctype="Letter Head", letter_head_name="Lilly", **values)).insert(ignore_permissions=True)
	for company in frappe.get_all("Company", pluck="name"):
		if frappe.get_meta("Company").has_field("default_letter_head"):
			frappe.db.set_value("Company", company, "default_letter_head", "Lilly", update_modified=False)


JOB_CARD_TICKET = """<style>@page{size:A5;margin:10mm}.t{font-family:Arial,sans-serif;color:#333}
.t h2{font-family:Georgia,serif;color:#9C4A55;margin:0 0 6px}.t table{width:100%;border-collapse:collapse}
.t td{border:1px solid #E8DDD3;padding:6px;vertical-align:top}.t td.k{background:#F5E6D3;width:35%;font-weight:bold}</style>
<div class="t"><h2>Job Card {{ doc.name }}</h2><table>
<tr><td class="k">Work Order</td><td>{{ doc.work_order }}</td></tr>
<tr><td class="k">Operation</td><td>{{ doc.operation }}</td></tr>
<tr><td class="k">Item</td><td>{{ doc.production_item }} {{ doc.item_name or "" }}</td></tr>
<tr><td class="k">Qty</td><td>{{ doc.for_quantity }}</td></tr>
<tr><td class="k">Workstation</td><td>{{ doc.workstation or "" }}</td></tr>
<tr><td class="k">Dye lot</td><td>{{ doc.get("dye_lot") or "" }}</td></tr>
<tr><td class="k">Wax pattern</td><td>{{ doc.get("wax_pattern_ref") or "" }}</td></tr>
</table><p style="font-size:10px;color:#6B6B6B">Internal ticket. No prices.</p></div>"""

MEASUREMENT_SHEET = """<style>.m{font-family:Arial,sans-serif;color:#333}.m h2{font-family:Georgia,serif;color:#9C4A55}
.m table{width:100%;border-collapse:collapse;margin-bottom:10px}.m td{border:1px solid #E8DDD3;padding:5px}
.m td.k{background:#F5E6D3;width:30%}</style>
<div class="m"><h2>Measurement Sheet {{ doc.name }} (rev {{ doc.revision or 0 }})</h2>
<table><tr><td class="k">Customer</td><td>{{ doc.customer }}</td><td class="k">Taken on</td><td>{{ doc.taken_on or "" }}</td></tr>
<tr><td class="k">Occasion</td><td>{{ doc.occasion or "" }}</td><td class="k">Event date</td><td>{{ doc.event_date or "" }}</td></tr></table>
{% set groups = {"Upper body": ["bust","under_bust","waist","high_hip","hip","shoulder_width","shoulder_to_bust_point","back_length","front_length","arm_length","bicep","wrist","neck"], "Lower body": ["waist_to_floor","waist_to_knee","inseam","thigh"], "Gown": ["dress_length","train_length","heel_height_planned"]} %}
{% for title, fields in groups.items() %}<h4>{{ title }}</h4><table>{% for f in fields %}<tr><td class="k">{{ frappe.get_meta(doc.doctype).get_label(f) }}</td><td>{{ doc.get(f) or "" }}</td></tr>{% endfor %}</table>{% endfor %}
<p><b>Posture:</b> {{ doc.posture_notes or "" }}</p><p><b>Fit preferences:</b> {{ doc.fit_preferences or "" }}</p>
<p style="font-size:10px;color:#6B6B6B">Internal. Not for customer distribution.</p></div>"""


def _print_format(name, doctype, html):
	values = {"doc_type": doctype, "print_format_type": "Jinja", "custom_format": 1, "standard": "No", "html": html, "disabled": 0}
	if frappe.db.exists("Print Format", name):
		doc = frappe.get_doc("Print Format", name)
		doc.update(values)
		doc.save(ignore_permissions=True)
	else:
		frappe.get_doc(dict(doctype="Print Format", name=name, module="Lilly Branding", **values)).insert(ignore_permissions=True)


def print_formats():
	_print_format("Lilly Job Card Ticket", "Job Card", JOB_CARD_TICKET)
	_print_format("Lilly Measurement Sheet", "Measurement Sheet", MEASUREMENT_SHEET)


CARDS = [
	("Orders this week", "Sales Order", [["Sales Order", "creation", "Timespan", "this week"]]),
	("Bridal events next month", "Sales Order", [["Sales Order", "event_date", "Timespan", "next month"]]),
	("Open Work Orders", "Work Order", [["Work Order", "status", "in", ["Not Started", "In Process"]]]),
	("Pending Job Cards", "Job Card", [["Job Card", "status", "in", ["Open", "Work In Progress"]]]),
	("Low stock (under 5)", "Bin", [["Bin", "actual_qty", "<", 5]]),
	("Unpaid invoices", "Sales Invoice", [["Sales Invoice", "status", "in", ["Unpaid", "Overdue", "Partly Paid"]]]),
]


def number_cards():
	for label, dt, filters in CARDS:
		values = {
			"label": label, "document_type": dt, "function": "Count", "type": "Document Type",
			"filters_json": json.dumps(filters), "is_public": 1, "show_percentage_stats": 0,
			"module": "Lilly Branding",
		}
		if frappe.db.exists("Number Card", label):
			doc = frappe.get_doc("Number Card", label)
			doc.update(values)
			doc.save(ignore_permissions=True)
		else:
			frappe.get_doc(dict(doctype="Number Card", **values)).insert(ignore_permissions=True)


WORKSPACES = {
	"Lilly Home": {
		"cards": [c[0] for c in CARDS],
		"shortcuts": [("Quotation", "Quotation"), ("Sales Order", "Sales Order"), ("Measurement Sheet", "Measurement Sheet"), ("POS Invoice", "POS Invoice")],
	},
	"Production - Batik": {"cards": [], "shortcuts": [("Work Order", "Work Order"), ("Job Card", "Job Card"), ("Dye lots (Serial No)", "Serial No")]},
	"Production - Sewing": {"cards": [], "shortcuts": [("Work Order", "Work Order"), ("Job Card", "Job Card"), ("BOM", "BOM")]},
	"Bridal & Bespoke": {"cards": [], "shortcuts": [("Measurement Sheet", "Measurement Sheet"), ("Sales Order", "Sales Order"), ("Quotation", "Quotation")]},
	"Retail & POS": {"cards": [], "shortcuts": [("POS Invoice", "POS Invoice"), ("Sales Invoice", "Sales Invoice"), ("Customer", "Customer")]},
	"Stock & Suppliers": {"cards": [], "shortcuts": [("Item", "Item"), ("Stock Entry", "Stock Entry"), ("Purchase Order", "Purchase Order"), ("Supplier", "Supplier")]},
}


def workspaces():
	for title, spec in WORKSPACES.items():
		content = [{"id": "h_" + str(i), "type": "header", "data": {"text": f"<span class=\"h4\">{title}</span>", "col": 12}} for i in (0,)]
		for i, card in enumerate(spec["cards"]):
			content.append({"id": f"c{i}", "type": "number_card", "data": {"number_card_name": card, "col": 4}})
		for i, (label, _dt) in enumerate(spec["shortcuts"]):
			content.append({"id": f"s{i}", "type": "shortcut", "data": {"shortcut_name": label, "col": 3}})
		values = {
			"label": title, "title": title, "module": "Lilly Branding", "public": 1, "is_hidden": 0,
			"content": json.dumps(content),
		}
		if frappe.db.exists("Workspace", title):
			doc = frappe.get_doc("Workspace", title)
			doc.update(values)
			doc.set("shortcuts", [])
			doc.set("number_cards", [])
		else:
			doc = frappe.get_doc(dict(doctype="Workspace", **values))
		for label, dt in spec["shortcuts"]:
			doc.append("shortcuts", {"label": label, "type": "DocType", "link_to": dt, "doc_view": "List"})
		for card in spec["cards"]:
			doc.append("number_cards", {"number_card_name": card, "label": card})
		doc.flags.ignore_permissions = True
		doc.save() if doc.get("__islocal") is None and frappe.db.exists("Workspace", title) else doc.insert()


def workspace_sidebars():
	if not frappe.db.exists("DocType", "Workspace Sidebar"):
		return
	items = [
		{"type": "Link", "label": t, "link_type": "Workspace", "link_to": t, "icon": ""}
		for t in WORKSPACES
	]
	if frappe.db.exists("Workspace Sidebar", "Lilly Home"):
		doc = frappe.get_doc("Workspace Sidebar", "Lilly Home")
		doc.set("items", [])
	else:
		doc = frappe.get_doc({"doctype": "Workspace Sidebar", "title": "Lilly Home"})
	for row in items:
		doc.append("items", row)
	doc.flags.ignore_permissions = True
	doc.save()
