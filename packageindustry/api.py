import frappe
from frappe import _
import json

@frappe.whitelist()
def send_catalogue(lead, email, whatsapp, attachments):
    """Send catalogue via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if isinstance(attachments, str):
            attachments = json.loads(attachments)
        
        catalogue_details = []
        for attachment_url in attachments:
            catalogue_entries = frappe.get_all("Catalogue Entry", 
                filters={"attachment": attachment_url, "status": "Enable"},
                fields=["catalogue_name", "attachment"])
            
            if catalogue_entries:
                catalogue_details.append(catalogue_entries[0])
            else:
                catalogue_details.append({
                    "catalogue_name": "Catalogue",
                    "attachment": attachment_url
                })
        
        if email:
            send_catalogue_email(lead_doc, email, catalogue_details)
        
        if whatsapp:
            send_catalogue_whatsapp(lead_doc, whatsapp, catalogue_details)
        
        frappe.msgprint(_("Catalogue sent successfully!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_catalogue: {str(e)}", "Catalogue Send Error")
        frappe.throw(_("Failed to send catalogue: {0}").format(str(e)))

def send_catalogue_email(lead_doc, email, catalogue_details):
    """Send catalogue via email with simple template"""
    try:
        subject = f"Catalogue - {lead_doc.company_name or lead_doc.lead_name}"
        
        # Simple catalogue list
        catalogue_rows = ""
        attachments_for_email = []
        
        for idx, catalogue in enumerate(catalogue_details, 1):
            catalogue_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{catalogue['catalogue_name']}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee;">
                    <a href="{catalogue['attachment']}" style="color: #007bff;">Download</a>
                </td>
            </tr>
            """
            
            # Attach files
            if catalogue['attachment']:
                try:
                    file_url = catalogue['attachment']
                    if file_url.startswith('/files/'):
                        file_path = frappe.get_site_path('public', file_url.lstrip('/'))
                        attachments_for_email.append({
                            'fname': catalogue['catalogue_name'] + '.pdf',
                            'fcontent': open(file_path, 'rb').read()
                        })
                except:
                    pass
        
        # Simple clean email template
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #000; margin-bottom: 20px;">Product Catalogue</h2>
            
            <p style="color: #000;">Dear {lead_doc.lead_name or 'Customer'},</p>
            <p style="color: #000;">Thank you for your interest. Please find the catalogue(s) below:</p>
            
            <table style="width: 100%; margin: 20px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Catalogue</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Link</th>
                    </tr>
                </thead>
                <tbody>
                    {catalogue_rows}
                </tbody>
            </table>
            
            <p style="margin-top: 20px; color: #000;">Please review and let us know if you need any information.</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our sales team.
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            attachments=attachments_for_email,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending catalogue email: {str(e)}", "Catalogue Email Error")
        raise e

def send_catalogue_whatsapp(lead_doc, whatsapp, catalogue_details):
    """Send catalogue via WhatsApp"""
    try:
        whatsapp = format_mobile_number(whatsapp)
        
        catalogue_list = ""
        for idx, catalogue in enumerate(catalogue_details, 1):
            catalogue_list += f"{idx}. {catalogue['catalogue_name']}\n"
            if catalogue['attachment']:
                catalogue_list += f"   Link: {catalogue['attachment']}\n"
        
        message = f"""
📚 Product Catalogue

Dear {lead_doc.lead_name or 'Customer'},

{catalogue_list}

Please review and contact us for any queries.
        """.strip()
        
        create_whatsapp_queue_entry(whatsapp, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Catalogue WhatsApp Error")

@frappe.whitelist()
def send_samples(lead, email, mobile, delivery_address, samples):
    """Send sample details via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if isinstance(samples, str):
            samples = json.loads(samples)
        
        sample_details = []
        for sample_name in samples:
            try:
                item_doc = frappe.get_doc("Item", sample_name)
                sample_details.append({
                    'name': sample_name,
                    'item_name': item_doc.item_name or sample_name,
                    'description': item_doc.description or ''
                })
            except:
                sample_details.append({
                    'name': sample_name,
                    'item_name': sample_name,
                    'description': ''
                })
        
        if email:
            send_sample_email(lead_doc, email, delivery_address, sample_details)
        
        if mobile:
            send_sample_whatsapp(lead_doc, mobile, delivery_address, sample_details)
        
        frappe.msgprint(_("Sample details sent successfully!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_samples: {str(e)}", "Sample Send Error")
        frappe.throw(_("Failed to send sample details: {0}").format(str(e)))

def send_sample_email(lead_doc, email, delivery_address, sample_details):
    """Send sample details via email with simple template"""
    try:
        subject = f"Sample Request - {lead_doc.company_name or lead_doc.lead_name}"
        
        sample_rows = ""
        for idx, sample in enumerate(sample_details, 1):
            sample_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{sample['name']}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{sample['item_name']}</td>
            </tr>
            """
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #000; margin-bottom: 20px;">Sample Request</h2>
            
            <p style="color: #000;"><strong>Delivery Address:</strong></p>
            <p style="background: #f5f5f5; padding: 10px; border-radius: 4px; color: #000;">{delivery_address}</p>
            
            <p style="margin-top: 20px; color: #000;"><strong>Requested Samples:</strong></p>
            <table style="width: 100%; margin: 10px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Item Code</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Item Name</th>
                    </tr>
                </thead>
                <tbody>
                    {sample_rows}
                </tbody>
            </table>
            
            <p style="margin-top: 20px; color: #000;">We will process your request and send tracking details once dispatched.</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our sales team.
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending sample email: {str(e)}", "Sample Email Error")
        raise e

def send_sample_whatsapp(lead_doc, mobile, delivery_address, sample_details):
    """Send sample details via WhatsApp"""
    try:
        mobile = format_mobile_number(mobile)
        
        sample_list = ""
        for idx, sample in enumerate(sample_details, 1):
            sample_list += f"{idx}. {sample['name']} - {sample['item_name']}\n"
        
        message = f"""
📦 Sample Request

Delivery Address:
{delivery_address}

Samples:
{sample_list}

We will send tracking details once dispatched.
        """.strip()
        
        create_whatsapp_queue_entry(mobile, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Sample WhatsApp Error")

@frappe.whitelist()
def send_design_files(lead, email=None, mobile=None, files=None):
    """Send design files via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if isinstance(files, str):
            files = json.loads(files)
        
        if not files:
            frappe.throw(_("No design files provided"))
        
        if email:
            send_design_files_email(lead_doc, email, files)
        
        if mobile:
            send_design_files_whatsapp(lead_doc, mobile, files)
        
        frappe.msgprint(_("Design files sent successfully!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_design_files: {str(e)}", "Design Files Send Error")
        frappe.throw(_("Failed to send design files: {0}").format(str(e)))

def send_design_files_email(lead_doc, email, files):
    """Send design files via email with simple template"""
    try:
        subject = f"Design Files - {lead_doc.company_name or lead_doc.lead_name}"
        
        files_rows = ""
        attachments_for_email = []
        
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Design File')
            
            files_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{description}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee;">
                    <a href="{file_url}" style="color: #007bff;">Download</a>
                </td>
            </tr>
            """
            
            # Attach files
            if file_url and file_url.startswith('/files/'):
                try:
                    file_path = frappe.get_site_path('public', file_url.lstrip('/'))
                    file_name = file_url.split('/')[-1]
                    attachments_for_email.append({
                        'fname': file_name,
                        'fcontent': open(file_path, 'rb').read()
                    })
                except:
                    pass
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #000; margin-bottom: 20px;">Design Files</h2>
            
            <p style="color: #000;">Dear {lead_doc.lead_name or 'Customer'},</p>
            <p style="color: #000;">Please find the design files below:</p>
            
            <table style="width: 100%; margin: 20px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Description</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Link</th>
                    </tr>
                </thead>
                <tbody>
                    {files_rows}
                </tbody>
            </table>
            
            <p style="margin-top: 20px; color: #000;">Please review and share your feedback.</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our team.
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            attachments=attachments_for_email,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending design files email: {str(e)}", "Design Files Email Error")
        raise e

def send_design_files_whatsapp(lead_doc, mobile, files):
    """Send design files via WhatsApp"""
    try:
        mobile = format_mobile_number(mobile)
        
        files_list = ""
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Design File')
            
            files_list += f"{idx}. {description}\n"
            if file_url:
                site_url = frappe.utils.get_url()
                full_url = site_url + file_url if file_url.startswith('/') else file_url
                files_list += f"   {full_url}\n"
        
        message = f"""
🎨 Design Files

Dear {lead_doc.lead_name or 'Customer'},

{files_list}

Please review and share your feedback.
        """.strip()
        
        create_whatsapp_queue_entry(mobile, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Design Files WhatsApp Error")

@frappe.whitelist()
def send_design_approved_files(lead, email=None, mobile=None, files=None):
    """Send design approved files via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if isinstance(files, str):
            files = json.loads(files)
        
        if not files:
            frappe.throw(_("No design approved files provided"))
        
        if email:
            send_design_approved_files_email(lead_doc, email, files)
        
        if mobile:
            send_design_approved_files_whatsapp(lead_doc, mobile, files)
        
        frappe.msgprint(_("Design approved files sent successfully!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_design_approved_files: {str(e)}", "Design Approved Files Send Error")
        frappe.throw(_("Failed to send design approved files: {0}").format(str(e)))

def send_design_approved_files_email(lead_doc, email, files):
    """Send design approved files via email with simple template"""
    try:
        subject = f"Design Approved Files - {lead_doc.company_name or lead_doc.lead_name}"
        
        files_rows = ""
        attachments_for_email = []
        
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Approved Design File')
            
            files_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{description}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee;">
                    <a href="{file_url}" style="color: #007bff;">Download</a>
                </td>
            </tr>
            """
            
            # Attach files
            if file_url and file_url.startswith('/files/'):
                try:
                    file_path = frappe.get_site_path('public', file_url.lstrip('/'))
                    file_name = file_url.split('/')[-1]
                    attachments_for_email.append({
                        'fname': file_name,
                        'fcontent': open(file_path, 'rb').read()
                    })
                except:
                    pass
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #28a745; margin-bottom: 20px;">✅ Design Approved</h2>
            
            <p style="color: #000;">Dear {lead_doc.lead_name or 'Customer'},</p>
            <p style="color: #000;">Great news! Your design has been approved. Please find the final approved design files below:</p>
            
            <table style="width: 100%; margin: 20px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Description</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Link</th>
                    </tr>
                </thead>
                <tbody>
                    {files_rows}
                </tbody>
            </table>
            
            <div style="background: #d4edda; padding: 15px; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; color: #155724;"><strong>Next Steps:</strong></p>
                <p style="margin: 5px 0; color: #155724;">• Production will begin based on this approved design</p>
                <p style="margin: 5px 0; color: #155724;">• We will keep you updated on the progress</p>
                <p style="margin: 5px 0; color: #155724;">• Please save these files for your records</p>
            </div>
            
            <p style="margin-top: 20px; color: #000;">Thank you for your confirmation!</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our team.
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            attachments=attachments_for_email,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending design approved files email: {str(e)}", "Design Approved Files Email Error")
        raise e

def send_design_approved_files_whatsapp(lead_doc, mobile, files):
    """Send design approved files via WhatsApp"""
    try:
        mobile = format_mobile_number(mobile)
        
        files_list = ""
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Approved Design File')
            
            files_list += f"{idx}. {description}\n"
            if file_url:
                site_url = frappe.utils.get_url()
                full_url = site_url + file_url if file_url.startswith('/') else file_url
                files_list += f"   {full_url}\n"
        
        message = f"""
✅ Design Approved

Dear {lead_doc.lead_name or 'Customer'},

Your design has been approved! Final files:

{files_list}

Next Steps:
- Production will begin
- We'll update you on progress
- Please save these files

Thank you!
        """.strip()
        
        create_whatsapp_queue_entry(mobile, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Design Approved Files WhatsApp Error")

@frappe.whitelist()
def send_plate_received_files(lead, email=None, mobile=None, files=None):
    """Send plate received files via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if isinstance(files, str):
            files = json.loads(files)
        
        if not files:
            frappe.throw(_("No plate received files provided"))
        
        if email:
            send_plate_received_files_email(lead_doc, email, files)
        
        if mobile:
            send_plate_received_files_whatsapp(lead_doc, mobile, files)
        
        frappe.msgprint(_("Plate received files sent successfully!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_plate_received_files: {str(e)}", "Plate Received Files Send Error")
        frappe.throw(_("Failed to send plate received files: {0}").format(str(e)))

def send_plate_received_files_email(lead_doc, email, files):
    """Send plate received files via email with simple template"""
    try:
        subject = f"Plate Received - {lead_doc.company_name or lead_doc.lead_name}"
        
        files_rows = ""
        attachments_for_email = []
        
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Plate File')
            
            files_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{description}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee;">
                    <a href="{file_url}" style="color: #007bff;">Download</a>
                </td>
            </tr>
            """
            
            # Attach files
            if file_url and file_url.startswith('/files/'):
                try:
                    file_path = frappe.get_site_path('public', file_url.lstrip('/'))
                    file_name = file_url.split('/')[-1]
                    attachments_for_email.append({
                        'fname': file_name,
                        'fcontent': open(file_path, 'rb').read()
                    })
                except:
                    pass
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #17a2b8; margin-bottom: 20px;">📋 Plate Received</h2>
            
            <p style="color: #000;">Dear {lead_doc.lead_name or 'Customer'},</p>
            <p style="color: #000;">We have received the plate(s). Please find the documentation below:</p>
            
            <table style="width: 100%; margin: 20px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Description</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Link</th>
                    </tr>
                </thead>
                <tbody>
                    {files_rows}
                </tbody>
            </table>
            
            <div style="background: #d1ecf1; padding: 15px; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; color: #0c5460;"><strong>Status Update:</strong></p>
                <p style="margin: 5px 0; color: #0c5460;">• Plate(s) have been received and verified</p>
                <p style="margin: 5px 0; color: #0c5460;">• Production will proceed as per schedule</p>
                <p style="margin: 5px 0; color: #0c5460;">• We will keep you updated on progress</p>
            </div>
            
            <p style="margin-top: 20px; color: #000;">Thank you for providing the plate(s).</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our team.
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            attachments=attachments_for_email,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending plate received files email: {str(e)}", "Plate Received Files Email Error")
        raise e

def send_plate_received_files_whatsapp(lead_doc, mobile, files):
    """Send plate received files via WhatsApp"""
    try:
        mobile = format_mobile_number(mobile)
        
        files_list = ""
        for idx, file_info in enumerate(files, 1):
            file_url = file_info.get('file_url', '')
            description = file_info.get('description', 'Plate File')
            
            files_list += f"{idx}. {description}\n"
            if file_url:
                site_url = frappe.utils.get_url()
                full_url = site_url + file_url if file_url.startswith('/') else file_url
                files_list += f"   {full_url}\n"
        
        message = f"""
📋 Plate Received

Dear {lead_doc.lead_name or 'Customer'},

Plate(s) received and verified:

{files_list}

Status:
- Plate(s) verified
- Production will proceed
- Updates will follow

Thank you!
        """.strip()
        
        create_whatsapp_queue_entry(mobile, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Plate Received Files WhatsApp Error")

@frappe.whitelist()
def send_quotation_email(lead, email, quotation_name=None, items=None):
    """Send quotation details via email"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        # Parse items if string
        if isinstance(items, str):
            items = json.loads(items)
        
        # Get or create quotation
        if quotation_name:
            quotation_doc = frappe.get_doc("Quotation", quotation_name)
        else:
            if not items:
                frappe.throw(_("No quotation items provided"))
            # Create new quotation
            quotation_doc = create_new_quotation(lead_doc, items)
        
        # Send email
        send_quotation_email_template(lead_doc, email, quotation_doc)
        
        frappe.msgprint(_("Quotation sent successfully!"), title=_("Success"), indicator="green")
        return {
            "status": "success",
            "quotation_name": quotation_doc.name
        }
        
    except Exception as e:
        frappe.log_error(f"Error in send_quotation_email: {str(e)}", "Quotation Email Error")
        frappe.throw(_("Failed to send quotation: {0}").format(str(e)))

def create_new_quotation(lead_doc, items):
    """Create new quotation from items"""
    try:
        quotation = frappe.get_doc({
            "doctype": "Quotation",
            "quotation_to": "Lead",
            "party_name": lead_doc.name,
            "customer_name": lead_doc.lead_name,
            "transaction_date": frappe.utils.today(),
            "valid_till": frappe.utils.add_days(frappe.utils.today(), 30),
            "items": []
        })
        
        # Add items
        for item in items:
            quotation.append("items", {
                "item_code": item.get("item_code"),
                "qty": item.get("quantity", 1),
                "rate": item.get("price", 0),
                "uom": frappe.db.get_value("Item", item.get("item_code"), "stock_uom") or "Nos"
            })
        
        quotation.insert(ignore_permissions=True)
        quotation.submit()
        frappe.db.commit()
        
        return quotation
        
    except Exception as e:
        frappe.log_error(f"Error creating quotation: {str(e)}", "Quotation Creation Error")
        raise e

def send_quotation_email_template(lead_doc, email, quotation_doc):
    """Send quotation via email with template"""
    try:
        subject = f"Quotation {quotation_doc.name} - {lead_doc.company_name or lead_doc.lead_name}"
        
        # Build items table
        items_rows = ""
        for idx, item in enumerate(quotation_doc.items, 1):
            items_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{item.item_code}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{item.item_name or item.item_code}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: center; color: #000;">{item.qty}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: right; color: #000;">₹{item.rate:,.2f}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: right; color: #000;">₹{item.amount:,.2f}</td>
            </tr>
            """
        
        # Build taxes section if exists
        taxes_section = ""
        if quotation_doc.taxes:
            tax_rows = ""
            for tax in quotation_doc.taxes:
                tax_rows += f"""
                <tr>
                    <td colspan="5" style="padding: 8px; text-align: right; color: #000;">{tax.description}</td>
                    <td style="padding: 8px; text-align: right; color: #000;">₹{tax.tax_amount:,.2f}</td>
                </tr>
                """
            taxes_section = tax_rows
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 800px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #000; margin-bottom: 20px;">Quotation</h2>
            
            <div style="background: #f5f5f5; padding: 15px; border-radius: 4px; margin-bottom: 20px;">
                <table style="width: 100%;">
                    <tr>
                        <td style="color: #000;"><strong>Quotation No:</strong></td>
                        <td style="color: #000;">{quotation_doc.name}</td>
                        <td style="color: #000;"><strong>Date:</strong></td>
                        <td style="color: #000;">{quotation_doc.transaction_date}</td>
                    </tr>
                    <tr>
                        <td style="color: #000;"><strong>Valid Till:</strong></td>
                        <td style="color: #000;">{quotation_doc.valid_till}</td>
                        <td style="color: #000;"><strong>Customer:</strong></td>
                        <td style="color: #000;">{lead_doc.lead_name}</td>
                    </tr>
                </table>
            </div>
            
            <p style="color: #000;">Dear {lead_doc.lead_name},</p>
            <p style="color: #000;">Thank you for your interest. Please find below the quotation for your requirements:</p>
            
            <table style="width: 100%; margin: 20px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #007bff; color: white;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Item Code</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Item Name</th>
                        <th style="padding: 10px; text-align: center; border-bottom: 2px solid #ddd;">Quantity</th>
                        <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Price</th>
                        <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd;">Amount</th>
                    </tr>
                </thead>
                <tbody>
                    {items_rows}
                    <tr style="border-top: 2px solid #ddd;">
                        <td colspan="5" style="padding: 10px; text-align: right; font-weight: bold; color: #000;">Subtotal:</td>
                        <td style="padding: 10px; text-align: right; font-weight: bold; color: #000;">₹{quotation_doc.total:,.2f}</td>
                    </tr>
                    {taxes_section}
                    <tr style="background: #007bff; color: white;">
                        <td colspan="5" style="padding: 12px; text-align: right; font-weight: bold; font-size: 16px;">Grand Total:</td>
                        <td style="padding: 12px; text-align: right; font-weight: bold; font-size: 16px;">₹{quotation_doc.grand_total:,.2f}</td>
                    </tr>
                </tbody>
            </table>
            
            <div style="background: #e7f3ff; padding: 15px; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; color: #000;"><strong>Terms & Conditions:</strong></p>
                <p style="margin: 5px 0; color: #000;">• This quotation is valid till {quotation_doc.valid_till}</p>
                <p style="margin: 5px 0; color: #000;">• Prices are subject to change without notice</p>
                <p style="margin: 5px 0; color: #000;">• Delivery as per discussion</p>
                <p style="margin: 5px 0; color: #000;">• Payment terms as agreed</p>
            </div>
            
            <p style="margin-top: 20px; color: #000;">For any queries or to place an order, please contact us.</p>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                This is an automated message. For queries, contact our sales team.
            </p>
        </div>
        """
        
        # Attach PDF if available
        attachments = []
        try:
            pdf_data = frappe.get_print("Quotation", quotation_doc.name, "Standard", as_pdf=True)
            attachments.append({
                'fname': f'{quotation_doc.name}.pdf',
                'fcontent': pdf_data
            })
        except Exception as pdf_error:
            frappe.log_error(f"Error generating PDF: {str(pdf_error)}", "Quotation PDF Error")
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            attachments=attachments,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending quotation email: {str(e)}", "Quotation Email Error")
        raise e

@frappe.whitelist()
def send_order_final(lead, email=None, mobile=None, quotation_name=None, advance_details=None):
    """Send final order confirmation via Email and/or WhatsApp"""
    try:
        lead_doc = frappe.get_doc("Lead", lead)
        
        if not quotation_name:
            quotations = frappe.get_all('Quotation', {
                'quotation_to': 'Lead',
                'party_name': lead,
                'docstatus': ['<', 2]
            }, ['name'], order_by='creation desc', limit=1)
            
            if not quotations:
                frappe.throw(_("No quotation found"))
            quotation_name = quotations[0].name
        
        quotation_doc = frappe.get_doc("Quotation", quotation_name)
        
        if isinstance(advance_details, str):
            advance_details = json.loads(advance_details)
        
        advance_amount = advance_details.get('amount', 0) if advance_details else 0
        advance_type = advance_details.get('type', '') if advance_details else ''
        
        order_items = []
        for item in quotation_doc.items:
            order_items.append({
                'item_code': item.item_code,
                'item_name': item.item_name,
                'quantity': item.qty,
                'rate': item.rate,
                'amount': item.amount
            })
        
        if email:
            send_order_final_email(lead_doc, email, quotation_doc, order_items, advance_amount, advance_type)
        if mobile:
            send_order_final_whatsapp(lead_doc, mobile, quotation_doc, order_items, advance_amount, advance_type)
        
        frappe.msgprint(_("Order confirmation sent successfully!"), title=_("Success"), indicator="green")
        
        return {
            "status": "success",
            "quotation_name": quotation_name,
            "total_amount": quotation_doc.grand_total
        }
        
    except Exception as e:
        frappe.log_error(f"Error in send_order_final: {str(e)}", "Order Final Error")
        frappe.throw(_("Failed to send order final: {0}").format(str(e)))

def send_order_final_email(lead_doc, email, quotation_doc, order_items, advance_amount, advance_type):
    """Send order confirmation via email with simple template"""
    try:
        subject = f"Order Confirmation - {lead_doc.company_name or lead_doc.lead_name}"
        
        order_rows = ""
        for idx, item in enumerate(order_items, 1):
            order_rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{idx}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{item['item_code']}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: center; color: #000;">{item['quantity']}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: right; color: #000;">₹{item['rate']:,.2f}</td>
                <td style="padding: 8px; border-bottom: 1px solid #eee; text-align: right; color: #000;">₹{item['amount']:,.2f}</td>
            </tr>
            """
        
        advance_section = ""
        if advance_amount > 0:
            advance_section = f"""
            <div style="background: #fff8dc; padding: 15px; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; color: #000;"><strong>Advance Payment:</strong></p>
                <p style="margin: 5px 0; color: #000;">Type: {advance_type}</p>
                <p style="margin: 5px 0; color: #000;">Amount: ₹{advance_amount:,.2f}</p>
                <p style="margin: 5px 0; color: #000;">Remaining: ₹{(quotation_doc.grand_total - advance_amount):,.2f}</p>
            </div>
            """
        
        # Fetch bank details from Company Print Options
        bank_details_section = ""
        try:
            company_name = quotation_doc.company
            bank_details = frappe.get_all(
                "Company Print Options",
                filters={"parent": company_name, "parenttype": "Company"},
                fields=["print_label", "print_value"],
                order_by="idx asc"
            )
            
            if bank_details:
                bank_rows = ""
                for detail in bank_details:
                    bank_rows += f"""
                    <tr>
                        <td style="padding: 8px; border-bottom: 1px solid #eee; width: 40%; font-weight: 500; color: #000;">{detail['print_label']}</td>
                        <td style="padding: 8px; border-bottom: 1px solid #eee; color: #000;">{detail['print_value']}</td>
                    </tr>
                    """
                
                bank_details_section = f"""
                <div style="background: #f0f8ff; padding: 15px; border-radius: 4px; margin: 20px 0;">
                    <p style="margin: 0 0 10px 0; color: #000;"><strong>Bank Details:</strong></p>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tbody>
                            {bank_rows}
                        </tbody>
                    </table>
                </div>
                """
        except Exception as e:
            frappe.log_error(f"Error fetching bank details: {str(e)}", "Bank Details Fetch Error")
        
        message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 700px; margin: 20px auto; padding: 20px;">
            <h2 style="color: #000; margin-bottom: 20px;">Order Confirmed</h2>
            
            <p style="color: #000;">Dear {lead_doc.lead_name or 'Customer'},</p>
            <p style="color: #000;">Your order has been successfully confirmed.</p>
            
            <p style="margin-top: 20px; color: #000;"><strong>Quotation:</strong> {quotation_doc.name}</p>
            
            {advance_section}
            
            {bank_details_section}
            
            <p style="margin-top: 20px; color: #000;"><strong>Order Items:</strong></p>
            <table style="width: 100%; margin: 10px 0; border-collapse: collapse;">
                <thead>
                    <tr style="background: #f5f5f5;">
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">No.</th>
                        <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd; color: #000;">Item</th>
                        <th style="padding: 10px; text-align: center; border-bottom: 2px solid #ddd; color: #000;">Qty</th>
                        <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd; color: #000;">Rate</th>
                        <th style="padding: 10px; text-align: right; border-bottom: 2px solid #ddd; color: #000;">Amount</th>
                    </tr>
                </thead>
                <tbody>
                    {order_rows}
                    <tr style="background: #f5f5f5; font-weight: bold;">
                        <td colspan="4" style="padding: 10px; text-align: right; color: #000;">Total:</td>
                        <td style="padding: 10px; text-align: right; color: #000;">₹{quotation_doc.grand_total:,.2f}</td>
                    </tr>
                </tbody>
            </table>
            
            <div style="background: #e7f3ff; padding: 15px; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; color: #000;"><strong>Next Steps:</strong></p>
                <p style="margin: 5px 0; color: #000;">• Production planning will begin</p>
                <p style="margin: 5px 0; color: #000;">• Our team will contact you with timeline</p>
                <p style="margin: 5px 0; color: #000;">• Delivery will be arranged upon completion</p>
            </div>
            
            <p style="color: #666; font-size: 12px; margin-top: 30px;">
                Thank you for your business!
            </p>
        </div>
        """
        
        frappe.sendmail(
            recipients=[email],
            subject=subject,
            message=message,
            delayed=False
        )
        
    except Exception as e:
        frappe.log_error(f"Error sending order final email: {str(e)}", "Order Final Email Error")
        raise e

def send_order_final_whatsapp(lead_doc, mobile, quotation_doc, order_items, advance_amount, advance_type):
    """Send order confirmation via WhatsApp"""
    try:
        mobile = format_mobile_number(mobile)
        
        items_list = ""
        for idx, item in enumerate(order_items, 1):
            items_list += f"{idx}. {item['item_code']} - Qty: {item['quantity']} × ₹{item['rate']:,.2f} = ₹{item['amount']:,.2f}\n"
        
        advance_text = ""
        if advance_amount > 0:
            advance_text = f"""
Advance Payment:
Type: {advance_type}
Amount: ₹{advance_amount:,.2f}
Remaining: ₹{(quotation_doc.grand_total - advance_amount):,.2f}

"""
        
        message = f"""
✅ Order Confirmed

Dear {lead_doc.lead_name or 'Customer'},

Quotation: {quotation_doc.name}

{advance_text}Order Items:
{items_list}
Total: ₹{quotation_doc.grand_total:,.2f}

Next Steps:
- Production will begin
- Our team will contact you
- Delivery upon completion

Thank you for your business!
        """.strip()
        
        create_whatsapp_queue_entry(mobile, message, lead_doc.name)
        
    except Exception as e:
        frappe.log_error(f"Error preparing WhatsApp: {str(e)}", "Order Final WhatsApp Error")

@frappe.whitelist()
def send_sales_order_whatsapp(sales_order, whatsapp):
    """Send sales order notification via WhatsApp"""
    try:
        sales_order_doc = frappe.get_doc("Sales Order", sales_order)
        whatsapp = format_mobile_number(whatsapp)
        
        # Build items list
        items_list = ""
        for idx, item in enumerate(sales_order_doc.items, 1):
            items_list += f"{idx}. {item.item_code} - Qty: {item.qty} × ₹{item.rate:,.2f} = ₹{item.amount:,.2f}\n"
        
        # Customer name
        customer_name = sales_order_doc.customer_name or sales_order_doc.customer
        
        # Build advance payment section if applicable
        advance_text = ""
        if sales_order_doc.advance_paid and sales_order_doc.advance_paid > 0:
            remaining = sales_order_doc.grand_total - sales_order_doc.advance_paid
            advance_text = f"""
Advance Paid: ₹{sales_order_doc.advance_paid:,.2f}
Balance Due: ₹{remaining:,.2f}

"""
        
        # Build WhatsApp message
        message = f"""
✅ Sales Order Confirmed

Dear {customer_name},

Sales Order: {sales_order_doc.name}
Date: {sales_order_doc.transaction_date}

Order Items:
{items_list}
Total Amount: ₹{sales_order_doc.grand_total:,.2f}

{advance_text}Delivery Date: {sales_order_doc.delivery_date}

Your order has been confirmed and will be processed shortly.

Thank you for your business!
        """.strip()
        
        # Create WhatsApp queue entry
        create_whatsapp_queue_entry(whatsapp, message, sales_order_doc.name)
        
        frappe.msgprint(_("Sales Order notification sent via WhatsApp!"), title=_("Success"), indicator="green")
        return True
        
    except Exception as e:
        frappe.log_error(f"Error in send_sales_order_whatsapp: {str(e)}", "Sales Order WhatsApp Error")
        # Don't throw error - just log it so the main process continues
        return False

# Helper functions
def format_mobile_number(mobile):
    """Format mobile number to international format"""
    mobile = mobile.strip().replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
    
    if not mobile.startswith("+"):
        if mobile.startswith("91"):
            mobile = "+" + mobile
        elif len(mobile) == 10:
            mobile = "+91" + mobile
        else:
            mobile = "+91" + mobile.lstrip("0")
    
    return mobile

def create_whatsapp_queue_entry(mobile, message, reference_name):
    """Create queue entry for WhatsApp messages"""
    try:
        doc = frappe.get_doc({
            "doctype": "Communication",
            "communication_type": "Chat",
            "content": message,
            "phone_no": mobile,
            "reference_doctype": "Lead",
            "reference_name": reference_name,
            "status": "Open"
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
    except Exception as e:
        frappe.log_error(f"Error creating WhatsApp queue: {str(e)}", "WhatsApp Queue Error")