
// // For license information, please see license.txt

// // frappe.ui.form.on("LR Update", {
// // 	refresh(frm) {

// // 	},
// // });
// frappe.ui.form.on('LR Update', {
//     refresh: function(frm) {
//         // કોઈ custom button જોઈએ તો અહીં add કરી શકાય
//     },
    
//     sample_log_entry: function(frm) {
//         // Sample Log Entry select થતાં details fetch કરવી
//         if (frm.doc.sample_log_entry && frm.doc.__islocal) {
//             fetch_sample_log_details(frm);
//         }
//     }
// });

// function fetch_sample_log_details(frm) {
//     frappe.call({
//         method: 'frappe.client.get',
//         args: {
//             doctype: 'Sample Log Entry',
//             name: frm.doc.sample_log_entry
//         },
//         callback: function(r) {
//             if (r.message) {
//                 let sample_log = r.message;
                
//                 // Lead details set કરવી
//                 frm.set_value('lead_name', sample_log.lead_name);
//                 frm.set_value('organization_name', sample_log.organization_name);
//                 frm.set_value('email_id', sample_log.email_id);
//                 frm.set_value('mobile_no', sample_log.mobile_no);
//                 frm.set_value('delivery_address', sample_log.delivery_address);
                
//                 // Sample items clear કરી ને નવી add કરવી
//                 frm.clear_table('sample_items');
                
//                 if (sample_log.sample_items) {
//                     sample_log.sample_items.forEach(function(item) {
//                         let child = frm.add_child('sample_items');
//                         child.sample_name = item.sample_name;
//                     });
//                 }
//                 frm.refresh_field('sample_items');
//             }
//         }
//     });
// }

frappe.ui.form.on('LR Update', {
    refresh: function(frm) {
        // કોઈ custom button જોઈએ તો અહીં add કરી શકાય
    },
    
    sample_log_entry: function(frm) {
        // Sample Log Entry select થતાં details fetch કરવી
        if (frm.doc.sample_log_entry && frm.doc.__islocal) {
            fetch_sample_log_details(frm);
        }
    },
    
    courier: function(frm) {
        // Courier ID થી Courier Name fetch કરો
        if (frm.doc.courier) {
            frappe.db.get_value('Courier Master', frm.doc.courier, 'courier_name', function(r) {
                if (r && r.courier_name) {
                    // Courier name field માં show કરો (જો અલગ field હોય તો)
                    frm.set_df_property('courier', 'description', 'Courier: ' + r.courier_name);
                }
            });
        }
    }
});

function fetch_sample_log_details(frm) {
    frappe.call({
        method: 'frappe.client.get',
        args: {
            doctype: 'Sample Log Entry',
            name: frm.doc.sample_log_entry
        },
        callback: function(r) {
            if (r.message) {
                let sample_log = r.message;
                
                // Lead details set કરવી
                frm.set_value('lead_name', sample_log.lead_name);
                frm.set_value('organization_name', sample_log.organization_name);
                frm.set_value('email_id', sample_log.email_id);
                frm.set_value('mobile_no', sample_log.mobile_no);
                frm.set_value('delivery_address', sample_log.delivery_address);
                
                // Courier set કરવું
                if (sample_log.courier) {
                    frm.set_value('courier', sample_log.courier);
                }
                
                // Sample items clear કરી ને નવી add કરવી
                frm.clear_table('sample_items');
                
                if (sample_log.sample_items) {
                    sample_log.sample_items.forEach(function(item) {
                        let child = frm.add_child('sample_items');
                        child.sample_name = item.sample_name;
                    });
                }
                
                frm.refresh_field('sample_items');
            }
        }
    });
}