
# # For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# from frappe.utils import nowdate

# class LRUpdate(Document):
#     def validate(self):
#         if self.sample_log_entry and not self.get("__islocal"):
#             # નવું document હોય તો જ fetch કરવું
#             return
        
#         if self.sample_log_entry and self.get("__islocal"):
#             self.fetch_sample_log_details()
    
#     def fetch_sample_log_details(self):
#         """Sample Log Entry માંથી details fetch કરવા"""
#         if not self.sample_log_entry:
#             return
        
#         sample_log = frappe.get_doc("Sample Log Entry", self.sample_log_entry)
        
#         # Lead details set કરવી
#         self.lead_name = sample_log.get("lead_name")
#         self.organization_name = sample_log.get("organization_name")
#         self.email_id = sample_log.get("email_id")
#         self.mobile_no = sample_log.get("mobile_no")
#         self.delivery_address = sample_log.get("delivery_address")
        
#         # Sample Items copy કરવી
#         self.set("sample_items", [])
#         if sample_log.get("sample_items"):
#             for item in sample_log.sample_items:
#                 self.append("sample_items", {
#                     "sample_name": item.get("sample_name")
#                 })
    
#     def on_submit(self):
#         """Submit કરતી વખતે email મોકલવો"""
#         self.send_lr_notification_email()
    
#     def send_lr_notification_email(self):
#         """Lead ની email પર LR details મોકલવી"""
#         if not self.email_id:
#             frappe.msgprint("Email ID not found. Email notification not sent.")
#             return
        
#         # Email subject અને message બનાવવો
#         subject = f"LR Update: {self.name} - Sample Dispatch Notification"
        
#         # Sample items list બનાવવી
#         sample_items_html = ""
#         if self.sample_items:
#             sample_items_html = "<ul>"
#             for item in self.sample_items:
#                 sample_items_html += f"<li>{item.sample_name}</li>"
#             sample_items_html += "</ul>"
        
#         # Courier name fetch કરવું
#         courier_name = self.courier if self.courier else "N/A"
        
#         message = f"""
#         <p>Dear {self.organization_name or 'Customer'},</p>
        
#         <p>Your sample has been dispatched with the following details:</p>
        
#         <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
#             <tr>
#                 <td><strong>LR Number</strong></td>
#                 <td>{self.lr_no}</td>
#             </tr>
#             <tr>
#                 <td><strong>LR Date</strong></td>
#                 <td>{frappe.format(self.lr_date, {'fieldtype': 'Date'})}</td>
#             </tr>
#             <tr>
#                 <td><strong>Courier</strong></td>
#                 <td>{courier_name}</td>
#             </tr>
#             <tr>
#                 <td><strong>Delivery Address</strong></td>
#                 <td>{self.delivery_address or 'N/A'}</td>
#             </tr>
#         </table>
        
#         <p><strong>Sample Items:</strong></p>
#         {sample_items_html}
        
#         <p>Please track your shipment using the LR number provided.</p>
        
#         <p>Best regards,<br>
#         {frappe.db.get_single_value('System Settings', 'company') or 'Your Company'}</p>
#         """
        
#         try:
#             frappe.sendmail(
#                 recipients=[self.email_id],
#                 subject=subject,
#                 message=message,
#                 now=True
#             )
#             frappe.msgprint(f"Email sent successfully to {self.email_id}")
#         except Exception as e:
#             frappe.log_error(f"Failed to send email: {str(e)}", "LR Update Email Error")
#             frappe.msgprint(f"Failed to send email: {str(e)}", indicator="red")

# For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# from frappe.utils import nowdate, get_url

# class LRUpdate(Document):
#     def validate(self):
#         if self.sample_log_entry and not self.get("__islocal"):
#             # નવું document હોય તો જ fetch કરવું
#             return
        
#         if self.sample_log_entry and self.get("__islocal"):
#             self.fetch_sample_log_details()
    
#     def fetch_sample_log_details(self):
#         """Sample Log Entry માંથી details fetch કરવા"""
#         if not self.sample_log_entry:
#             return
        
#         sample_log = frappe.get_doc("Sample Log Entry", self.sample_log_entry)
        
#         # Lead details set કરવી
#         self.lead_name = sample_log.get("lead_name")
#         self.organization_name = sample_log.get("organization_name")
#         self.email_id = sample_log.get("email_id")
#         self.mobile_no = sample_log.get("mobile_no")
#         self.delivery_address = sample_log.get("delivery_address")
        
#         # Sample Items copy કરવી
#         self.set("sample_items", [])
#         if sample_log.get("sample_items"):
#             for item in sample_log.sample_items:
#                 self.append("sample_items", {
#                     "sample_name": item.get("sample_name")
#                 })
    
#     def on_submit(self):
#         """Submit કરતી વખતે email મોકલવો"""
#         self.send_lr_notification_email()
    
#     def send_lr_notification_email(self):
#         """Lead ની email પર LR details મોકલવી"""
#         if not self.email_id:
#             frappe.msgprint("Email ID not found. Email notification not sent.")
#             return
        
#         # Company name get કરવું - multiple sources તપાસવા
#         company_name = self.get_company_name()
        
#         # Email subject અને message બનાવવો
#         subject = f"LR Update: {self.name} - Sample Dispatch Notification"
        
#         # Sample items list બનાવવી
#         sample_items_html = ""
#         if self.sample_items:
#             sample_items_html = "<ul>"
#             for item in self.sample_items:
#                 sample_items_html += f"<li>{item.sample_name}</li>"
#             sample_items_html += "</ul>"
        
#         # Courier name fetch કરવું
#         courier_name = self.courier if self.courier else "N/A"
        
#         # Format LR Date
#         from frappe.utils import formatdate
#         lr_date_formatted = formatdate(self.lr_date, "dd-MM-yyyy") if self.lr_date else "N/A"
        
#         message = f"""
#         <p>Dear {self.organization_name or 'Customer'},</p>
        
#         <p>Your sample has been ready to dispatched with the following details:</p>
        
#         <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
#             <tr>
#                 <td><strong>LR Number</strong></td>
#                 <td>{self.lr_no}</td>
#             </tr>
#             <tr>
#                 <td><strong>LR Date</strong></td>
#                 <td>{lr_date_formatted}</td>
#             </tr>
#             <tr>
#                 <td><strong>Courier</strong></td>
#                 <td>{courier_name}</td>
#             </tr>
#             <tr>
#                 <td><strong>Delivery Address</strong></td>
#                 <td>{self.delivery_address or 'N/A'}</td>
#             </tr>
#         </table>
        
#         <p><strong>Sample Items:</strong></p>
#         {sample_items_html}
        
#         <p>Please track your shipment using the LR number provided.</p>
        
#         <p>Best regards,<br>
#         {company_name}</p>
#         """
        
#         try:
#             frappe.sendmail(
#                 recipients=[self.email_id],
#                 subject=subject,
#                 message=message,
#                 now=True
#             )
#             frappe.msgprint(f"Email sent successfully to {self.email_id}")
#         except Exception as e:
#             frappe.log_error(f"Failed to send email: {str(e)}", "LR Update Email Error")
#             frappe.msgprint(f"Failed to send email: {str(e)}", indicator="red")
    
#     def get_company_name(self):
#         """Company name fetch કરવું - multiple sources માંથી"""
#         company_name = None
        
#         # Method 1: Default Company
#         try:
#             default_company = frappe.defaults.get_user_default("Company")
#             if default_company:
#                 company_name = default_company
#         except:
#             pass
        
#         # Method 2: First Company in database
#         if not company_name:
#             try:
#                 companies = frappe.get_all("Company", limit=1)
#                 if companies:
#                     company_name = companies[0].name
#             except:
#                 pass
        
#         # Method 3: Global Defaults
#         if not company_name:
#             try:
#                 from frappe.defaults import get_global_default
#                 company_name = get_global_default("company")
#             except:
#                 pass
        
#         # Method 4: Fallback
#         if not company_name:
#             company_name = "Your Company"
        
#         return company_name


# # For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# from frappe.utils import nowdate

# class LRUpdate(Document):
#     def validate(self):
#         if self.sample_log_entry and not self.get("__islocal"):
#             # નવું document હોય તો જ fetch કરવું
#             return
        
#         if self.sample_log_entry and self.get("__islocal"):
#             self.fetch_sample_log_details()
    
#     def fetch_sample_log_details(self):
#         """Sample Log Entry માંથી details fetch કરવા"""
#         if not self.sample_log_entry:
#             return
        
#         sample_log = frappe.get_doc("Sample Log Entry", self.sample_log_entry)
        
#         # Lead details set કરવી
#         self.lead_name = sample_log.get("lead_name")
#         self.organization_name = sample_log.get("organization_name")
#         self.email_id = sample_log.get("email_id")
#         self.mobile_no = sample_log.get("mobile_no")
#         self.delivery_address = sample_log.get("delivery_address")
        
#         # Sample Items copy કરવી
#         self.set("sample_items", [])
#         if sample_log.get("sample_items"):
#             for item in sample_log.sample_items:
#                 self.append("sample_items", {
#                     "sample_name": item.get("sample_name")
#                 })
    
#     def on_submit(self):
#         """Submit કરતી વખતે email મોકલવો"""
#         self.send_lr_notification_email()
    
#     def send_lr_notification_email(self):
#         """Lead ની email પર LR details મોકલવી"""
#         if not self.email_id:
#             frappe.msgprint("Email ID not found. Email notification not sent.")
#             return
        
#         # Email subject અને message બનાવવો
#         subject = f"LR Update: {self.name} - Sample Dispatch Notification"
        
#         # Sample items list બનાવવી
#         sample_items_html = ""
#         if self.sample_items:
#             sample_items_html = "<ul>"
#             for item in self.sample_items:
#                 sample_items_html += f"<li>{item.sample_name}</li>"
#             sample_items_html += "</ul>"
        
#         # Courier name fetch કરવું
#         courier_name = self.courier if self.courier else "N/A"
        
#         message = f"""
#         <p>Dear {self.organization_name or 'Customer'},</p>
        
#         <p>Your sample has been dispatched with the following details:</p>
        
#         <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%;">
#             <tr>
#                 <td><strong>LR Number</strong></td>
#                 <td>{self.lr_no}</td>
#             </tr>
#             <tr>
#                 <td><strong>LR Date</strong></td>
#                 <td>{frappe.format(self.lr_date, {'fieldtype': 'Date'})}</td>
#             </tr>
#             <tr>
#                 <td><strong>Courier</strong></td>
#                 <td>{courier_name}</td>
#             </tr>
#             <tr>
#                 <td><strong>Delivery Address</strong></td>
#                 <td>{self.delivery_address or 'N/A'}</td>
#             </tr>
#         </table>
        
#         <p><strong>Sample Items:</strong></p>
#         {sample_items_html}
        
#         <p>Please track your shipment using the LR number provided.</p>
        
#         <p>Best regards,<br>
#         {frappe.db.get_single_value('System Settings', 'company') or 'Your Company'}</p>
#         """
        
#         try:
#             frappe.sendmail(
#                 recipients=[self.email_id],
#                 subject=subject,
#                 message=message,
#                 now=True
#             )
#             frappe.msgprint(f"Email sent successfully to {self.email_id}")
#         except Exception as e:
#             frappe.log_error(f"Failed to send email: {str(e)}", "LR Update Email Error")
#             frappe.msgprint(f"Failed to send email: {str(e)}", indicator="red")

# For license information, please see license.txt

# Copyright (c) 2025, Your Company and contributors
# For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# from frappe import _


# class LRUpdate(Document):
#     def validate(self):
#         """Validate LR Update before saving"""
#         self.validate_mandatory_fields()
    
#     def validate_mandatory_fields(self):
#         """Check all mandatory fields are filled"""
#         if not self.sample_log_entry:
#             frappe.throw(_("Sample Log Entry is mandatory"))
        
#         if not self.lr_no:
#             frappe.throw(_("LR No is mandatory"))
        
#         if not self.lr_date:
#             frappe.throw(_("LR Date is mandatory"))
        
#         if not self.courier:
#             frappe.throw(_("Courier is mandatory"))
    
#     def on_submit(self):
#         """Actions after document is submitted"""
#         self.update_sample_log_status()
#         self.send_dispatch_notification()
    
#     def after_insert(self):
#         """Actions after document is inserted (saved for first time)"""
#         self.update_sample_log_status()
#         self.send_dispatch_notification()
    
#     def update_sample_log_status(self):
#         """Update Sample Log Entry status to Delivered"""
#         if self.sample_log_entry:
#             try:
#                 sample_log = frappe.get_doc("Sample Log Entry", self.sample_log_entry)
#                 sample_log.status = "Delivered"
#                 sample_log.save(ignore_permissions=True)
#                 frappe.db.commit()
                
#                 frappe.msgprint(
#                     _("Sample Log Entry status updated to Delivered"),
#                     alert=True,
#                     indicator="green"
#                 )
#             except Exception as e:
#                 frappe.log_error(f"Error updating Sample Log Entry: {str(e)}")
#                 frappe.msgprint(
#                     _("Warning: Failed to update Sample Log Entry status"),
#                     alert=True,
#                     indicator="orange"
#                 )
    
#     def send_dispatch_notification(self):
#         """Send email notification to customer with dispatch details"""
#         if not self.email_id:
#             frappe.log_error(f"No email found for LR Update: {self.name}")
#             return
        
#         # Fetch Courier Name
#         courier_name = self.courier
#         if self.courier:
#             try:
#                 courier_doc = frappe.get_doc("Courier Master", self.courier)
#                 courier_name = courier_doc.courier_name or self.courier
#             except:
#                 courier_name = self.courier
        
#         # Build sample items list
#         sample_items_html = ""
#         if self.sample_items:
#             for item in self.sample_items:
#                 sample_items_html += f"<li>{item.sample_name}</li>"
        
#         # Email subject
#         subject = f"LR Update: {self.name} - Sample Dispatch Notification"
        
#         # Email message
#         message = f"""
#         <p>Dear {self.organization_name or self.lead_name or 'Customer'},</p>
        
#         <p>Your sample has been ready to dispatched with the following details:</p>
        
#         <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%; max-width: 600px;">
#             <tr>
#                 <td style="padding: 8px;"><strong>LR Number</strong></td>
#                 <td style="padding: 8px;">{self.lr_no or ''}</td>
#             </tr>
#             <tr>
#                 <td style="padding: 8px;"><strong>LR Date</strong></td>
#                 <td style="padding: 8px;">{self.lr_date or ''}</td>
#             </tr>
#             <tr>
#                 <td style="padding: 8px;"><strong>Courier</strong></td>
#                 <td style="padding: 8px;">{courier_name}</td>
#             </tr>
#             <tr>
#                 <td style="padding: 8px;"><strong>Delivery Address</strong></td>
#                 <td style="padding: 8px;">{self.delivery_address or ''}</td>
#             </tr>
#         </table>
        
#         <p><strong>Sample Items:</strong></p>
#         <ul>
#             {sample_items_html}
#         </ul>
        
#         <p>Please track your shipment using the LR number provided.</p>
        
#         <p>Thank you for your business!</p>
#         """
        
#         # Send email
#         try:
#             frappe.sendmail(
#                 recipients=[self.email_id],
#                 subject=subject,
#                 message=message,
#                 delayed=False
#             )
            
#             frappe.msgprint(
#                 _("Dispatch notification email sent successfully to {0}").format(self.email_id),
#                 alert=True,
#                 indicator="green"
#             )
            
#             # Log success
#             frappe.logger().info(f"Email sent for LR Update {self.name} to {self.email_id}")
            
#         except Exception as e:
#             frappe.log_error(f"Failed to send email for {self.name}: {str(e)}", "LR Update Email Error")
#             frappe.msgprint(
#                 _("Warning: Failed to send dispatch notification email"),
#                 alert=True,
#                 indicator="orange"
#             )


# @frappe.whitelist()
# def get_sample_log_details(sample_log_entry):
#     """API method to fetch Sample Log Entry details"""
#     if not sample_log_entry:
#         return {}
    
#     try:
#         sample_log = frappe.get_doc("Sample Log Entry", sample_log_entry)
#         return {
#             "lead_name": sample_log.lead_name,
#             "organization_name": sample_log.organization_name,
#             "email_id": sample_log.email_id,
#             "mobile_no": sample_log.mobile_no,
#             "delivery_address": sample_log.delivery_address,
#             "sample_items": [{"sample_name": item.sample_name} for item in sample_log.sample_items]
#         }
#     except Exception as e:
#         frappe.throw(_("Error fetching Sample Log Entry: {0}").format(str(e)))

import frappe
from frappe.model.document import Document
from frappe import _


class LRUpdate(Document):
    def validate(self):
        """Validate LR Update before saving"""
        self.validate_mandatory_fields()
    
    def validate_mandatory_fields(self):
        """Check all mandatory fields are filled"""
        if not self.sample_log_entry:
            frappe.throw(_("Sample Log Entry is mandatory"))
        
        if not self.lr_no:
            frappe.throw(_("LR No is mandatory"))
        
        if not self.lr_date:
            frappe.throw(_("LR Date is mandatory"))
        
        if not self.courier:
            frappe.throw(_("Courier is mandatory"))
    
    def on_submit(self):
        """Actions after document is submitted - EMAIL અહીં મોકલાશે"""
        self.update_sample_log_status()
        self.send_dispatch_notification()
    
    # ⚠️ after_insert method ને REMOVE કર્યો - જેથી save પર email ન જાય
    # હવે માત્ર submit પર જ email અને status update થશે
    
    def update_sample_log_status(self):
        """Update Sample Log Entry status to Delivered"""
        if self.sample_log_entry:
            try:
                sample_log = frappe.get_doc("Sample Log Entry", self.sample_log_entry)
                sample_log.status = "Delivered"
                sample_log.save(ignore_permissions=True)
                frappe.db.commit()
                
                frappe.msgprint(
                    _("Sample Log Entry status updated to Delivered"),
                    alert=True,
                    indicator="green"
                )
            except Exception as e:
                frappe.log_error(f"Error updating Sample Log Entry: {str(e)}")
                frappe.msgprint(
                    _("Warning: Failed to update Sample Log Entry status"),
                    alert=True,
                    indicator="orange"
                )
    
    def send_dispatch_notification(self):
        """Send email notification to customer with dispatch details"""
        if not self.email_id:
            frappe.log_error(f"No email found for LR Update: {self.name}")
            return
        
        # Fetch Courier Name
        courier_name = self.courier
        if self.courier:
            try:
                courier_doc = frappe.get_doc("Courier Master", self.courier)
                courier_name = courier_doc.courier_name or self.courier
            except:
                courier_name = self.courier
        
        # Build sample items list
        sample_items_html = ""
        if self.sample_items:
            for item in self.sample_items:
                sample_items_html += f"<li>{item.sample_name}</li>"
        
        # Email subject
        subject = f"LR Update: {self.name} - Sample Dispatch Notification"
        
        # Email message
        message = f"""
        <p>Dear {self.organization_name or self.lead_name or 'Customer'},</p>
        
        <p>Your sample has been dispatched with the following details:</p>
        
        <table border="1" cellpadding="5" cellspacing="0" style="border-collapse: collapse; width: 100%; max-width: 600px;">
            <tr>
                <td style="padding: 8px;"><strong>LR Number</strong></td>
                <td style="padding: 8px;">{self.lr_no or ''}</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>LR Date</strong></td>
                <td style="padding: 8px;">{self.lr_date or ''}</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Courier</strong></td>
                <td style="padding: 8px;">{courier_name}</td>
            </tr>
            <tr>
                <td style="padding: 8px;"><strong>Delivery Address</strong></td>
                <td style="padding: 8px;">{self.delivery_address or ''}</td>
            </tr>
        </table>
        
        <p><strong>Sample Items:</strong></p>
        <ul>
            {sample_items_html}
        </ul>
        
        <p>Please track your shipment using the LR number provided.</p>
        
        <p>Thank you for your business!</p>
        """
        
        # Send email
        try:
            frappe.sendmail(
                recipients=[self.email_id],
                subject=subject,
                message=message,
                delayed=False
            )
            
            frappe.msgprint(
                _("Dispatch notification email sent successfully to {0}").format(self.email_id),
                alert=True,
                indicator="green"
            )
            
            # Log success
            frappe.logger().info(f"Email sent for LR Update {self.name} to {self.email_id}")
            
        except Exception as e:
            frappe.log_error(f"Failed to send email for {self.name}: {str(e)}", "LR Update Email Error")
            frappe.msgprint(
                _("Warning: Failed to send dispatch notification email"),
                alert=True,
                indicator="orange"
            )


@frappe.whitelist()
def get_sample_log_details(sample_log_entry):
    """API method to fetch Sample Log Entry details"""
    if not sample_log_entry:
        return {}
    
    try:
        sample_log = frappe.get_doc("Sample Log Entry", sample_log_entry)
        return {
            "lead_name": sample_log.lead_name,
            "organization_name": sample_log.organization_name,
            "email_id": sample_log.email_id,
            "mobile_no": sample_log.mobile_no,
            "delivery_address": sample_log.delivery_address,
            "sample_items": [{"sample_name": item.sample_name} for item in sample_log.sample_items]
        }
    except Exception as e:
        frappe.throw(_("Error fetching Sample Log Entry: {0}").format(str(e)))