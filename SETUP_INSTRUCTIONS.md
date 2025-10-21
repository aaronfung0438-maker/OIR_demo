# OIR P12 Setup Instructions

## Database Configuration

**IMPORTANT**: Before running this application, you need to configure your database connection.

### Step 1: Configure Database Settings

Edit the file `program/flask_app/database_config.py` and replace the placeholder values:

```python
# Replace these with your actual database information:
SERVER = 'YOUR_SERVER_NAME'      # Your SQL Server name/IP
DATABASE = 'YOUR_DATABASE_NAME'  # Your database name
USERNAME = 'YOUR_USERNAME'       # Your database username
PASSWORD = 'YOUR_PASSWORD'       # Your database password
```

### Step 2: Configure Flask Secret Key

Edit the file `program/flask_app/app_sql.py` and replace:

```python
app.secret_key = 'CHANGE-THIS-TO-A-RANDOM-SECRET-KEY-IN-PRODUCTION'
```

With a strong, random secret key for production use.

### Step 3: Install Dependencies

```bash
cd program/flask_app
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python run.py
```

## Security Notes

- Never commit real database credentials to version control
- Use environment variables or config files for sensitive data
- Change the Flask secret key for production deployments
- The `.gitignore` file is configured to prevent accidental commits of sensitive files

## File Structure

- `program/flask_app/` - Main Flask application
- `template/` - Excel report templates
- `database/` - Database files (excluded from git)
- `excel_report/` - Generated reports (excluded from git)
