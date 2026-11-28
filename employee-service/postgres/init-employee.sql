\getenv employee_password EMPLOYEE_DB_PASSWORD

CREATE ROLE employee_service LOGIN PASSWORD :'employee_password';
ALTER DATABASE employee_db OWNER TO employee_service;
REVOKE ALL ON DATABASE employee_db FROM PUBLIC;
