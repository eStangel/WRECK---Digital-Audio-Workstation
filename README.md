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
   On macOS, you install it in your terminal via Homebrew by running these commands:
```bash
brew install postgresql
brew services start postgresql
```
   To install it on another OS (Windows, Ubuntu, etc.), help yourself ;-)

   Then log into PostgreSQL:
```bash
psql postgres
```
   Next, create a user and database:
```bash
CREATE USER <your_user_name> WITH PASSWORD '<your_password>';
CREATE DATABASE <your_database_name> OWNER <your_user_name>;
```
   Then create a .env file in the root folder, in which you define DATABASE_URL and enter 
   your database connection string like this:
```
DATABASE_URL=postgresql://<your_user_name>:<your_password>@localhost:5432/<your_database_name>
```
   After completing this step, go to ```/db/models/session.py``` and run the file.

   To verify the setup, try connecting to the database:
```bash
psql -U <your_user_name> -d <your_database_name>
```
   If you can connect successfully, PostgreSQL is up and running!

4. The last thing to do is to create a random secret key, that will be used to sign the JWT
   tokens for authentication. To generate a secure random secret key, run:
```bash
openssl rand -hex 32
```
   Copy the output to a variable called SECRET_KEY in your .env file.
```
SECRET_KEY=<your_secret_key>
```

Once you've set this up, you're good to go. Have fun!


## Usage

Run the program from the project root in your terminal: 
```bash
python main.py
```
Open your web browser and go to:
```
http://127.0.0.1:8000/docs
```
Click the ```/register``` endpoint and then the ```Try It Out``` button in the upper right.
Enter your login credentials in the fields to register as a user.

After that, use the green ```Authorize``` button in the upper right to log in with your 
username and password and access all application features.

First, create a project folder by using the ```POST /projects``` endpoint.
Then retrieve the ID of your project by using ```GET /projects```.
Next, create a track folder where your recorded clips will be saved:
```POST /projects/id/{project_id}/tracks/{track_name}```
Retrieve the track ID using the Tracks ```GET``` endpoints, then use it for recording:
```POST /projects/id/{project_id}/tracks/id/{track_id}/clips```.

All files will be saved in your user directory in your ```WRECK_Projects``` folder.

If you want to rename a project or track, you can use the corresponding ```PATCH``` endpoints.
You can also ```DELETE``` a clip, track or project. 

Warning: Deleting a track removes all clips in its folder.
Deleting a project removes all associated tracks and their clips.

Play a recorded clip via the```POST /projects/id/{project_id}/tracks/id/{track_id}/clips/id/{clip_id}```
endpoint. Stop it before it finishes via ```POST /clips/stop```.