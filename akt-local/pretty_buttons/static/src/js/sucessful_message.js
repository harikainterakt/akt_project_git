/** @odoo-module **/

import { FormController } from "@web/views/form/form_controller";
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { useService } from "@web/core/utils/hooks";

patch(FormController.prototype, "onsave_notification", {
    setup() {
        this._super(...arguments);
        this.notification = useService("notification");
       
        // dialog service:
        this.dialog = useService("dialog");

    },

    async saveButtonClicked() {

        const data = this.model.root.data; // <-- Define 'data'

        // const user = this.env.services.user;
        // const selectedCompanyId = data.company_id && data.company_id[0]; // Get the selected company ID
        
        // if (user && user.companies && selectedCompanyId) {
        //     const userCompanies = user.companies;
            
        //     if (!userCompanies.some(c => c.id === selectedCompanyId)) {
        //         this.notification.add(_t("You are creating a record in a different company. Please check the company before saving the record."), {
        //             title: _t("Access Error"),
        //             type: "danger",
        //         });
        //         return;
        //     }
        // }


       // Get phone, mobile, name, and email fields from the form
        const phone = data.phone;
        const mobile = data.mobile;
        const name = data.name; 
        const email = data.email; 
        const month = data.month;
        const target_amount = data.target_amount;
        const achieved_target = data.achieved_target;
        const vat = data.vat; 

        // ==============================================
        // Mapping of field names to user-friendly labels 
        // for sales.order
        // ===============================================
        const fieldLabels = {
            partner_id: "If Customer ",
            partner_invoice_id: "Invoice Address",
            partner_shipping_id: "Delivery Address",
            pricelist_id: "Pricelist",
        };

        // ==========================================================================
        // Function to validate phone number and mobile number in contcats module
        // ==========================================================================

            // Function to clean and validate phone numbers (removes spaces, dashes, etc.)

        function isValidPhoneNumber(number) {
            if (!number) return true; // Allow empty phone fields

            const cleanedNumber = number.replace(/[\s\-\(\)]+/g, ""); // Remove spaces, dashes, parentheses
            const regex = /^\+?\d{10,15}$/; // Allows optional + and 10-15 digits

            return regex.test(cleanedNumber); // Validate phone number
        }

            // Validate phone number

        if (!isValidPhoneNumber(phone)) {
            this.notification.add(_t("Invalid Phone Number! It must be a valid number 10-15 digits (with country code)."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if phone number is invalid
        }

        // Validate mobile number

        if (!isValidPhoneNumber(mobile)) {
            this.notification.add(_t("Invalid Mobile Number! It must be a valid number 10-15 digits (with country code)."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if mobile number is invalid
        }
              
        // =========================================
        // Email validation in contacts module 
        // ==========================================

             // Function to validate email format
        function isValidEmail(email) {
            if (!email) return true; // Email is required
            const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/; // Basic email format validation
            return regex.test(email);
        }
        
        if (!isValidEmail(email)) {
            this.notification.add(_t("Invalid Email! Please enter a valid email address (e.g., user@example.com)."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if email is invalid
        }
                      
        // ===============================================
        // Name Validation in contacts module
        // ===============================================
        
        if ("name" in data && !data.name) {
            this.notification.add(_t("Name is required! Please fill in the required field."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if name is missing
        }  
              
        // ===========================================
        // Month Validation in Sales goals module
        // ============================================
        
        if ("month" in data && !data.month) {
            this.notification.add(_t("Month is required! Please fill in the required field."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if name is missing
        } 
        
        // ===================================================
        // target_amount validation in sales goals module
        // ===================================================

        function isValidtarget_amount(target_amount) {
            if (!target_amount) return true; // Allow empty values
        
            const regex = /^\d+(\.\d+)?$/; // Only allows numbers and decimals
            return regex.test(target_amount);
        }
        
        if (!isValidtarget_amount(target_amount)) {
            this.notification.add(_t("Invalid Target Amount! Please enter only numeric values (e.g., 123 or 123.45)."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if target_amount is invalid
        }

        // ====================================================
        // achieved_target validation in sales goals module
        // ====================================================

            // Check if required fields (like achieved_target) are missing **BEFORE SAVING**

        function isValidachieved_target(achieved_target) {
            if (!achieved_target) return true; // Allow empty values
        
            const regex = /^\d+(\.\d+)?$/; // Only allows numbers and decimals
            return regex.test(achieved_target);
        }

        // Validate achieved_target before saving
        if (!isValidachieved_target(achieved_target)) {
            this.notification.add(_t("Invalid Target Amount! Please enter only numeric values (e.g., 123 or 123.45)."), {
                title: _t("Validation Error"),
                type: "danger",
            });
            return; // Stop execution if achieved_target is invalid
        }

        // ==========================================
        // GST (VAT) validation in cotacts module
        // ===========================================

        function isValidGST(vat) {
            if (!vat) return true; // Allow empty VAT numbers if optional
            const regex = /^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}[Z]{1}[0-9A-Z]{1}$/; 
            return regex.test(vat);
        }

        // Check if the VAT (GST) field exists in the form before validation
        const vatFieldElement = document.querySelector(`[name="vat"]`);
        if (vatFieldElement && "vat" in data) {
            if (!isValidGST(vat)) {
                this.notification.add(_t("Invalid GST Number! Please enter a valid GSTIN (e.g., 22AAAAA0000A1Z5)."), {
                    title: _t("Validation Error"),
                    type: "danger",
                });
                return; // Stop execution if GST number is invalid
            }
        }

        // ==================================
        // Check if the form is in "create" 
        // mode while creating a new company in company menu 
        // as the "name validation" is coming for company creation
        //  AND for sales order validaion also
        // ==================================
        
        const isCreating = !data.id;  // If there's no ID, it's a new record

        for (const field in fieldLabels) {
            const fieldElement = document.querySelector(`[name="${field}"]`); // Check if field exists in DOM

            // Skip validation for 'partner_id' if we are creating a new company in companies menu
            if (isCreating && field === "partner_id") {
                continue; // Don't validate 'partner_id' during creation
            }

            if (fieldElement && field in data && !data[field]) {  
                
                // Validate only if field is present in the form and its value is empty
                
                this.notification.add(_t(`${fieldLabels[field]} is required! Please fill in the required field.`), {
                    title: _t("Validation Error"),
                    type: "danger",
                });
                return; // Stop execution if any required field is missing
            }
        }

        // =====================================
        // Confirmation Dialog Before Saving
        // =====================================
        let confirmed = false;
        if (this.dialog && this.dialog.confirm) {
            // Use the Odoo dialog service if available.
            confirmed = await this.dialog.confirm({
                title: _t("Confirmation"),
                body: _t("Are you sure you want to save the record?"),
            });
        } else {
            // Fallback to using the native confirm dialog.
            confirmed = window.confirm(_t("Are you sure you want to save the record?"));
        }
        if  (!confirmed) {
            return;
        }
        
        // ===========================================
        // If all validations pass, proceed to save 
        // *** commented as I have given the dialogue 
        // so there is no use ,that's why I have commented
        // ===========================================
       
        try {
            // Capture the result from the original _super method call
            const result = await this._super.apply(this, arguments);
            // Only if the result is truthy and includes an 'id' do we show the success message.
            if (result && result.id) {
                this.notification.add(_t("Record saved successfully!"), {
                    title: _t("Success"),
                    type: "success",
                });
            }
        } catch (error) {
            console.error("Error saving record:", error);
            // Odoo will handle other errors, but no success message will be shown
            if (error.message.includes("not allowed")) {
                this.notification.add(_t("Access denied: You do not have permission to perform this action."), {
                    title: _t("Access Error"),
                    type: "danger",
                });
            }
        }
    },
});















// /** @odoo-module **/

// import { FormController } from "@web/views/form/form_controller";
// import { patch } from "@web/core/utils/patch";
// import { _t } from "@web/core/l10n/translation";
// import { useService } from "@web/core/utils/hooks";

// patch(FormController.prototype, "onsave_notification", {
//     setup() {
//         this._super(...arguments);
//         this.notification = useService("notification");
//     },

//     async saveButtonClicked() {
//         const data = this.model.root.data;

//         // Get phone, mobile, name, and email fields from the form
//         const phone = data.phone;
//         const mobile = data.mobile;
//         const name = data.name;
//         const email = data.email;
//         const month = data.month;
//         const target_amount = data.target_amount;
//         const achieved_target = data.achieved_target;

//         // Mapping of field names to user-friendly labels
//         const fieldLabels = {
//             partner_id: "If Customer ",
//             partner_invoice_id: "Invoice Address",
//             partner_shipping_id: "Delivery Address",
//             pricelist_id: "Pricelist",
//         };

//         // Function to clean and validate phone numbers
//         function isValidPhoneNumber(number) {
//             if (!number) return true;
//             const cleanedNumber = number.replace(/[\s\-\(\)]+/g, "");
//             const regex = /^\+?\d{10,15}$/;
//             return regex.test(cleanedNumber);
//         }

//         // Validate phone number
//         if (!isValidPhoneNumber(phone)) {
//             this.notification.add(_t("Invalid Phone Number! It must be a valid number 10-15 digits (with country code)."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         // Validate mobile number
//         if (!isValidPhoneNumber(mobile)) {
//             this.notification.add(_t("Invalid Mobile Number! It must be a valid number 10-15 digits (with country code)."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         // Function to validate email format
//         function isValidEmail(email) {
//             if (!email) return true;
//             const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
//             return regex.test(email);
//         }

//         // Validate email
//         if (!isValidEmail(email)) {
//             this.notification.add(_t("Invalid Email! Please enter a valid email address (e.g., user@example.com)."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         // Validate required fields
//         if (!name) {
//             this.notification.add(_t("Name is required! Please fill in the required field."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         if ("month" in data && !data.month) {
//             this.notification.add(_t("Month is required! Please fill in the required field."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         function isValidNumberField(value) {
//             if (!value) return true;
//             const regex = /^\d+(\.\d+)?$/;
//             return regex.test(value);
//         }

//         if (!isValidNumberField(target_amount)) {
//             this.notification.add(_t("Invalid Target Amount! Please enter only numeric values (e.g., 123 or 123.45)."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         if (!isValidNumberField(achieved_target)) {
//             this.notification.add(_t("Invalid Achieved Target! Please enter only numeric values (e.g., 123 or 123.45)."), {
//                 title: _t("Validation Error"),
//                 type: "danger",
//             });
//             return;
//         }

//         // Check required fields for Sales Order form
//         const isCreating = !data.id;

//         for (const field in fieldLabels) {
//             const fieldElement = document.querySelector(`[name="${field}"]`);

//             if (isCreating && field === "partner_id") {
//                 continue;
//             }

//             if (fieldElement && field in data && !data[field]) {
//                 this.notification.add(_t(`${fieldLabels[field]} is required! Please fill in the required field.`), {
//                     title: _t("Validation Error"),
//                     type: "danger",
//                 });
//                 return;
//             }
//         }

//         // Save Record with Proper Error Handling
//         try {
//             // Attempt to save the record
//             await this._super.apply(this, arguments);
            
//             // If no access error occurred, show success message
//             this.notification.add(_t("Record saved successfully!"), {
//                 title: _t("Success"),
//                 type: "success",
//             });
//         } catch (error) {
//             console.error("Error saving record:", error);

//             // Detect Access Error and prevent saving
//             if (error.message.includes("AccessError")) {
//                 this.notification.add(_t("Access Error! You do not have the necessary permissions to save this record."), {
//                     title: _t("Access Error"),
//                     type: "danger",
//                 });
//                 return;  // Prevent further execution
//             }

//             throw error;  // Re-throw other unexpected errors
//         }
//     },
// });
