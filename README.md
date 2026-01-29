## Installation

1. Clone the repo:  
```bash
git clone https://github.com/eStangel/WRECK---Digital-Audio-Workstation.git
cd WRECK---Digital-Audio-Workstation
```
2. Create and activate a virtual environment, then install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```
3. You will need to set up a PostgreSQL server for the database. 
   On mac, you install it in your terminal via Homebrew by running these commands:
```bash
brew install postgresql
brew services start postgresql
```
   To install it on another OS (Windows, Ubuntu,...), help yourself ;-)

   Then log into PostgreSQL:
```bash
psql postgres
```
   Next, create a user and database:
```bash
CREATE USER <your_user_name> WITH PASSWORD '<your_password>';
CREATE DATABASE <your_database_name> OWNER <your_user_name>;
```
   Then create a .env file, in which you define DATABASE_URL and enter your database connection 
   string like this:
```
DATABASE_URL=postgresql://<your_user_name>:<your_password>@localhost:5432/<your_database_name>
```
   When you've done this, go to /db/models/session.py and run the file.

   To verify, try to connect to the database:
```bash
psql -U <your_user_name> -d <your_database_name>
```
   If you can connect successfully, PostgreSQL is up and running!



Once you've set this up, you're good to go. Have fun!