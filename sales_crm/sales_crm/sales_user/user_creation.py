
import frappe
from urllib.parse import parse_qs, urlparse
from frappe.utils import get_request_site_address
import frappe.core.doctype.user.user as user_core
from frappe.core.doctype.user.user import User
import importlib


@frappe.whitelist()
def create_user(docname):
    doc = frappe.get_doc("CRM Sales Users", docname)

    if frappe.db.exists("User", doc.email):
        user = frappe.get_doc("User", doc.email)

        if not doc.enable:
            user.enabled = 0
            user.save(ignore_permissions=True)
            delete_user_permissions(user.name)
            frappe.db.commit()
            return f"{user.name} disabled and permissions removed"

        user.enabled = 1
        user.first_name = doc.full_name
        user.role_profile_name = doc.role_profile
        user.module_profile = doc.module_profile
        user.save(ignore_permissions=True)

        if doc.region:
            add_user_permission(user.name, "Region", doc.region)
        if doc.country:
            add_user_permission(user.name, "Country", doc.country)

        frappe.db.commit()
        return f"{user.name} updated"

    if not doc.enable:
        return "User not created because 'Enable' is unchecked"

    user = frappe.get_doc({
        "doctype": "User",
        "email": doc.email,
        "first_name": doc.full_name,
        "send_welcome_email": 0,
        "enabled": 1,
        "role_profile_name": doc.role_profile,
        "module_profile": doc.module_profile
    })
    user.insert(ignore_permissions=True)

    if doc.region:
        add_user_permission(user.name, "Region", doc.region)
    if doc.country:
        add_user_permission(user.name, "Country", doc.country)

    frappe.db.commit()
    return f"{user.name} created"


def add_user_permission(user, doctype, docname):
    if not frappe.db.exists("User Permission", {"user": user, "allow": doctype, "for_value": docname}):
        up = frappe.get_doc({
            "doctype": "User Permission",
            "user": user,
            "allow": doctype,
            "for_value": docname,
            "apply_to_all_doctypes": 0
        })
        up.insert(ignore_permissions=True)
        frappe.db.commit()


def delete_user_permissions(user):
    perms = frappe.get_all("User Permission", filters={"user": user}, pluck="name")
    for perm in perms:
        frappe.delete_doc("User Permission", perm, ignore_permissions=True)


@frappe.whitelist()
def on_update(doc, method=None):
    if not doc.email:
        return

    if frappe.db.exists("User", doc.email):
        user = frappe.get_doc("User", doc.email)

        if not doc.enable:
            user.enabled = 0
            user.save(ignore_permissions=True)
            delete_user_permissions(user.name)
            frappe.db.commit()
        else:
            user.enabled = 1
            user.first_name = doc.full_name
            user.role_profile_name = doc.role_profile
            user.module_profile = doc.module_profile
            user.save(ignore_permissions=True)

            if doc.region:
                add_user_permission(user.name, "Region", doc.region)
            if doc.country:
                add_user_permission(user.name, "Country", doc.country)

            frappe.db.commit()


@frappe.whitelist()
def reset_passwords(user):
    user = frappe.get_doc("User", user)
    link = user.reset_password()
    user.password_reset_mail(link=link)
    return f"Password reset link sent to {user}"


