-- Retrieved SQL Scripts
-- Generated from: output/view_scripts.json
-- Table list: input/tbl_list.txt
-- Total scripts: 4

-- ========== CFMAST ==========
CREATE VIEW edm_prod.dp_eda_bwc_cfmast_d_rg AS
SELECT customer_id, customer_name, segment_code, create_date
FROM source_bwc.cfmast
WHERE site_id = 'MY';

-- ========== LNMAST ==========
CREATE VIEW edm_prod.dp_eda_lns_lnmast_d AS
SELECT loan_id, loan_type, principal_amount, interest_rate
FROM source_lns.lnmast
WHERE loan_status IN ('ACTIVE', 'PENDING');

-- ========== TCLS_APPDETAILS ==========
CREATE VIEW edm_prod.dp_eda_clr_tcls_appdetails_d AS
SELECT app_id, applicant_name, submission_date, approval_status
FROM source_clr.tcls_appdetails
WHERE region = 'APAC';

-- ========== CUSTOMER_CUSTOMER_LINK ==========
CREATE VIEW edm_prod.dp_eda_kyc_customer_customer_link_m_my AS
SELECT link_id, primary_customer_id, secondary_customer_id, relationship_type
FROM source_kyc.customer_customer_link
WHERE country_code = 'MY';

