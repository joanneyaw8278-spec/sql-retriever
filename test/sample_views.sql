-- Sample CREATE VIEW scripts for testing
-- This file contains 12 views total
-- Comments should be stripped from output

CREATE VIEW edm_prod.dp_eda_bwc_cfmast_d_rg AS
SELECT customer_id, customer_name, segment_code, create_date
FROM source_bwc.cfmast
WHERE site_id = 'MY';

CREATE VIEW edm_prod.dp_eda_bwc_acmast_d_rg AS
SELECT account_id, account_type, balance, status
FROM source_bwc.acmast
WHERE active_flag = 'Y';

CREATE VIEW edm_prod.dp_eda_lns_lnmast_d AS
SELECT loan_id, loan_type, principal_amount, interest_rate
FROM source_lns.lnmast
WHERE loan_status IN ('ACTIVE', 'PENDING');

CREATE VIEW edm_prod.dp_eda_clr_tcls_appdetails_d AS
SELECT app_id, applicant_name, submission_date, approval_status
FROM source_clr.tcls_appdetails
WHERE region = 'APAC';

CREATE VIEW edm_prod.dp_eda_kyc_customer_customer_link_m_my AS
SELECT link_id, primary_customer_id, secondary_customer_id, relationship_type
FROM source_kyc.customer_customer_link
WHERE country_code = 'MY';

CREATE VIEW edm_prod.dp_eda_crm_contacthist_d AS
SELECT contact_id, customer_id, contact_date, channel, outcome
FROM source_crm.contacthist
WHERE contact_date >= '2024-01-01';

CREATE VIEW edm_prod.dp_eda_pfs_txnhist_d_my AS
SELECT txn_id, account_id, txn_date, txn_amount, txn_type
FROM source_pfs.txnhist
WHERE site_id = 'MY';

CREATE VIEW edm_prod.dp_eda_cards_cardmast_m AS
SELECT card_id, card_number, card_type, expiry_date, credit_limit
FROM source_cards.cardmast
WHERE card_status = 'ACTIVE';

CREATE VIEW edm_prod.dp_eda_inv_portfolio_d_rg AS
SELECT portfolio_id, customer_id, asset_class, market_value
FROM source_inv.portfolio
WHERE region IN ('MY', 'SG');

CREATE VIEW edm_prod.dp_eda_risk_scoring_m_my AS
SELECT score_id, customer_id, risk_score, score_date, model_version
FROM source_risk.scoring
WHERE country = 'MY';

CREATE VIEW edm_prod.dp_eda_fin_glbalance_y AS
SELECT gl_account, fiscal_year, opening_balance, closing_balance
FROM source_fin.glbalance
WHERE fiscal_year = 2024;

CREATE VIEW edm_prod.dp_eda_hr_employee_d AS
SELECT employee_id, employee_name, department, hire_date, status
FROM source_hr.employee
WHERE employment_status = 'ACTIVE';
