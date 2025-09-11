// Copyright (c) 2025, Khaja Kareem Shaik and contributors
// For license information, please see license.txt

// frappe.ui.form.on('CRM Sales Users', {
// 	// refresh: function(frm) {

// 	// }
// });
frappe.ui.form.on("CRM Sales Users", {
    refresh: function(frm) {
        if (!frm.is_new() && frm.doc.email) {
            frm.add_custom_button(__('Create User'), function() {
                frappe.confirm(
                    'Are you sure you want to create or update this user?',
                    function() {
                        frappe.call({
                            method: "sales_crm.sales_crm.sales_user.user_creation.create_user",
                            args: {
                                docname: frm.doc.name
                            },
                            callback: function(r) {
                                if (!r.exc) {
                                    frappe.msgprint(__("Result: " + r.message));
                                    frm.reload_doc();
                                }
                            }
                        });
                    }
                );
            });

            if (frm.doc.email) {
                frm.add_custom_button(__('Reset Password'), function() {
                    frappe.confirm(
                        'Send reset password link to ' + frm.doc.email + '?',
                        function() {
                            frappe.call({
                                method: "sales_crm.sales_crm.sales_user.user_creation.reset_passwords",
                                args: {
                                    user: frm.doc.email
                                },
                                callback: function(r) {
                                    if (!r.exc) {
                                        frappe.msgprint(__("Password reset link sent to: " + frm.doc.email));
                                    }
                                }
                            });
                        }
                    );
                });
            }
        }
    }
});

