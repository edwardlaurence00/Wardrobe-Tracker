# WARDROBE TRACKER

---

## Description

### Problem
I am a college student in Manila. Whenever I have face-to-face classes, I stay at a place in Manila, but on days with either online classes or no classes at all, I go back to my hometown in Bulacan. I created this solution to help myself keep track of where my clothes are. Instead of forgetting or misremembering where my clothes are, I decided to manage them using a web app. This app could be helpful for anyone staying in multiple living spaces.

---

### Features
This is a **CRUD web app** made using **Flask**. Users can:

- Register and log in with their own accounts. Each account has its own clothes and locations.
- Add locations such as `self` (currently wearing), `home`, `dorm`, `laundry(home)`, `laundry(dorm)`, `home2`, etc.
- Add clothes with optional descriptions.
- Assign clothes to different locations and move them freely.
- Delete clothes.
- Delete locations. When a location is deleted, any clothes attached to it are automatically moved to the `self` (currently wearing) location.
- The `self` location cannot be deleted, as it represents the default location.

---

### Database
The app uses **SQLite3** with a database named `wardrobe.db`. The tables are:

1. **Users**
   - `id` – an auto-incrementing primary key.
   - `username` – a unique username.
   - `hash` – a hashed password.

2. **Locations**
   - `id` – an auto-incrementing primary key.
   - `user_id` – a foreign key referencing the owner user.
   - `name` – the location name.

3. **Clothes**
   - `id` – an auto-incrementing primary key.
   - `user_id` – a foreign key referencing the owner user.
   - `location_id` – a foreign key referencing the location.
   - `name` – the clothing name.
   - `description` – an optional description.

---

### Routes

- **`/login`**
  Renders `login.html` with a username and password field, along with a login button. The login procedure is triggered when a POST request is made (login button pressed).
  ![log in page](images/login.png)

- **`/register`**
  Renders `register.html` with username, password, and confirm password fields, along with a register button. The register procedure is triggered via POST. The username must be unique, and the password must match the confirm password. Passwords are securely hashed before storage.
  ![registration page](images/register.png)

- **`/` (Home)**
  Renders `home.html`, displaying all clothes and their current locations. Users can update the location of clothes using a dropdown menu. After clicking the update button, a POST request updates the database.
    ![home page](images/home.png)

- **`/clothes`**
  Renders `clothes.html`, showing a table of all clothes with a delete button for each item (routes to `/delete_clothes`). Users can add new clothes through a form that sends a POST request to add the item to the database.
    ![clothes page](images/clothes.png)

- **`/delete_clothes`**
  Deletes a clothing item from the database and then redirects back to `/clothes`.

- **`/locations`**
  Renders `locations.html`, showing a table of all locations with a delete button for each (routes to `/delete_location`). Users can add new locations through a form that sends a POST request.
    ![locations page](images/locations.png)

- **`/delete_location`**
  Deletes a location from the database. Any clothes attached to that location are automatically moved to the default `self` location. The `self` location cannot be deleted. Afterwards, the user is redirected to `/locations`.

---

### Additional Notes
- I originally used the `apology.html` template from the CS50 problem sets but replaced it with **flash messages** for better user feedback. This decision was made to make the website more professional looking by remov ing the meme templates.
- I encountered a problem where the `/login` route clears the session to ensure no user is logged in, but this also cleared the flash messages. I solved this by saving the flash messages in a separate variable before clearing the session and restoring them afterward.
- All SQL queries check the session’s `user_id` to ensure users cannot edit other users' data, even if they know or guess the IDs of other users' data.
- I considered replacing the CS50 SQL library with a different SQL library independent of CS50. However, for the scope of this project and the CS50 course, CS50 SQL was sufficient. I may explore other SQL libraries in the future if I want to deploy this app publicly.
- I chose to make a CRUD website using Flask because it was something I had not done before. I was already getting comfortable with C through my college classes, and I was confident in my Python skills, with some knowledge of HTML, CSS, and JavaScript. Tackling Flask was a new challenge for me, which made the development process both educational and enjoyable.

- I felt that updating the locations of clothes was the main feature of the app, so I placed it on the main page for easy access. I put the adding and deleting of locations and clothes on separate pages to reduce the risk of accidental creation or deletion.


---

