INSERT INTO users (email, full_name, role) VALUES
('author@example.com','Alice Author','author'),
('legal@example.com','Larry Legal','legal'),
('qa@example.com','Quinn QA','qa'),
('approver@example.com','Ava Approver','final_approver'),
('quality@example.com','Quincy Quality','quality_head');

INSERT INTO jurisdiction_profiles (jurisdiction_code, legal_requirements, retention_min, retention_max, signature_requirements)
VALUES
('US-FDA', '["21 CFR Part 11 audit trails", "Validation per Annex 11 and Q10"]'::jsonb, 5, 25, '{"assurance": "password+MFA"}'::jsonb),
('EU-EMA', '["Annex 11", "eIDAS assurance"]'::jsonb, 5, 30, '{"assurance": "high"}'::jsonb);