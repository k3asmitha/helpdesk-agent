CREATE TABLE employees (id text PRIMARY KEY, name text, annual_leave int, leave_used int);
CREATE TABLE leave_requests (id serial PRIMARY KEY, employee_id text REFERENCES employees, start_date date, end_date date, status text);
CREATE TABLE tickets (id serial PRIMARY KEY, employee_id text REFERENCES employees, title text, status text DEFAULT 'Open', created_at timestamptz DEFAULT now());
-- All data is fictional.
INSERT INTO employees VALUES ('E101','Asha Rao',24,5), ('E102','Ravi Kumar',24,9), ('E103','Meera Shah',24,20);
INSERT INTO leave_requests (employee_id,start_date,end_date,status) VALUES
 ('E102','2027-01-11','2027-01-13','Pending'), ('E101','2026-11-02','2026-11-03','Approved');
INSERT INTO tickets (employee_id,title,status) VALUES ('E102','VPN disconnects often','In Progress');
-- Least privilege: the app can read, and can only INSERT tickets.
\getenv app_password APP_DB_PASSWORD
CREATE ROLE helpdesk_app LOGIN PASSWORD :'app_password';
GRANT SELECT ON employees, leave_requests, tickets TO helpdesk_app;
GRANT INSERT ON tickets TO helpdesk_app;
GRANT USAGE ON SEQUENCE tickets_id_seq TO helpdesk_app;
