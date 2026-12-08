# Morsel on Apple Watch

Two shortcuts made in Apple's **Shortcuts** app on your iPhone. They sync to your Apple Watch.

- **Morsel calories** shows today's calories, what's left, and carbs, fat and protein.
- **Morsel shopping** lets you choose a shopping list, then tick off one or more items.

Both read the summaries Morsel keeps up to date. Morsel updates them whenever it's open and something changes. If you log food on another device, open Morsel there once and the watch will show it.

## 1. Get your access code

In Morsel, go to **More → Apple Watch → Copy access code**.

The code lets the shortcuts read and change your Morsel data. Only paste it into Shortcuts on your own iPhone, and don't share it.

## 2. Shortcut: Morsel calories

In Shortcuts, tap **+** and name the shortcut **Morsel calories**. Add these actions in order. Search for each action by the name in bold.

1. **Text**: paste your access code.
2. **Get Contents of URL**
   - URL: `https://securetoken.googleapis.com/v1/token?key=AIzaSyAL8q6zsXIHjBFjcCW4Tg2YIIWYtMapOKw`
   - Tap the arrow to show more options.
   - Method: **POST**.
   - Request Body: **Form**.
   - Add two **Text** fields:
     - `grant_type` = `refresh_token`
     - `refresh_token` = the **Text** variable from step 1.
3. **Set Variable**: name it `Auth`.
4. **Get Dictionary Value**: Get **Value** for `id_token` in **Auth**. Then add **Set Variable**: name it `Token`.
5. **Get Dictionary Value**: Get **Value** for `user_id` in **Auth**. Make sure it says **Auth**, not Token. Then add **Set Variable**: name it `Uid`.
6. (Nothing to add for this step. Steps 4 and 5 already include the Set Variable actions.)
7. **Get Contents of URL**
   - URL: `https://firestore.googleapis.com/v1/projects/recipefoodlogginggroceriesapp/databases/(default)/documents/data/users/`, then the **Uid** variable, then `/watch`. There are no spaces anywhere in the URL.
   - Method: **GET**.
   - Add a header:
     - Key: `Authorization`
     - Value: `Bearer `, with a space after it, then the **Token** variable.
8. **Set Variable**: name it `Today`.
9. **Get Dictionary Value**: Get **Value** for `fields.date.stringValue` in **Today**.
10. **Set Variable**: name it `Day`.
11. **Format Date**
    - Date: **Current Date**.
    - Date Format: **Custom**.
    - Format string: `yyyy-MM-dd`.
12. **If** **Day** **is** **Formatted Date**:
    - **Get Dictionary Value**: Get **Value** for `fields.text.stringValue` in **Today**. Set Variable `Line1`.
    - **Get Dictionary Value**: Get **Value** for `fields.left.stringValue` in **Today**. Set Variable `Line2`.
    - **Get Dictionary Value**: Get **Value** for `fields.macros.stringValue` in **Today**. Set Variable `Line3`.
    - **Show Result**: **Line1**, a new line, **Line2**, a new line, **Line3**.
13. **Otherwise**:
    - **Show Result**: `Nothing logged today`.
14. **End If**.

Tap the **ⓘ** button at the bottom, or the shortcut name at the top, and turn on **Show on Apple Watch**.

## 3. Shortcut: Morsel shopping

Make a new shortcut named **Morsel shopping**.

1. Add steps 1 to 4 from **Morsel calories**: the access code **Text**, **Get Contents of URL** for the token, **Set Variable** `Auth`, then **Get Dictionary Value** for `id_token` in Auth and **Set Variable** `Token`. You can copy them across.
2. **Get Contents of URL**
   - URL: `https://firestore.googleapis.com/v1/projects/recipefoodlogginggroceriesapp/databases/(default)/documents/settings/watchshop`
   - Method: **GET**.
   - Header: `Authorization` = `Bearer ` and the **Token** variable, as before.
3. **Get Dictionary Value**: Get **Value** for `fields.lists.mapValue.fields` in **Contents of URL**.
4. **Set Variable**: name it `Lists`.
5. **Get Dictionary Value**: Get **All Keys** in **Lists**.
6. **Choose from List**: prompt `Which list?`.
7. **Get Dictionary Value**: Get **Value** for **Chosen Item** in **Lists**.
8. **Get Dictionary Value**: Get **Value** for `mapValue.fields` in **Dictionary Value**.
9. **Set Variable**: name it `Items`.
10. **Get Dictionary Value**: Get **All Keys** in **Items**.
11. **Choose from List**
    - Prompt: `Tick off`.
    - Turn on **Select Multiple**.
12. **Repeat with Each** item in **Chosen Item**:
    - **Get Dictionary Value**: Get **Value** for **Repeat Item** in **Items**. Pick Repeat Item with **Select Variable**; don't type the words.
    - **Get Dictionary Value**: Get **Value** for `stringValue` in **Dictionary Value**.
    - **Set Variable**: name it `ID`.
    - **Text**: type exactly this, on one line:
      `{"fields":{"on":{"booleanValue":true},"w":{"booleanValue":true}}}`
    - **Get Contents of URL**
      - URL: `https://firestore.googleapis.com/v1/projects/recipefoodlogginggroceriesapp/databases/(default)/documents/checks/`, then the **ID** variable.
      - Method: **PATCH**.
      - Headers:
        - `Authorization` = `Bearer ` and the **Token** variable.
        - `Content-Type` = `application/json`
      - Request Body: **File**, then choose the **Text** from the step above.
13. **End Repeat**.
14. **Show Result**: `Ticked`.

Turn on **Show on Apple Watch** for this shortcut too.

## 4. Put them on the watch face

- On the watch, open the **Shortcuts** app to run either shortcut.
- To add one to a watch face: press and hold the face, tap **Edit**, swipe to the complications, tap one, choose **Shortcuts**, then choose **Morsel calories**.
- Watch faces can't show the calorie number directly, so the complication shows a Shortcuts icon. Tap it to see the number.

## If you get "No value was found for dictionary key 'fields'"

This means Morsel's data server sent back an error instead of your data. To see the error, add a **Quick Look** action straight after the **Get Contents of URL** step that reads the data, then run the shortcut:

- **NOT_FOUND**: Morsel hasn't saved the summary yet. Open Morsel on your iPhone, close it completely and reopen it so it loads the latest version, then wait a few seconds. For the shopping list, tick or add any item once.
- **PERMISSION_DENIED** or **UNAUTHENTICATED**: the Token or Uid is wrong. Check that steps 4 and 5 read from **Auth**, and that there's a space after `Bearer`.
- **INVALID_ARGUMENT** or **Invalid path**: the Uid is empty, so the URL contains `users//watch`. Check step 5.

Remove the Quick Look once it works.

## If ticking says "Ticked" but nothing changes in Morsel

The shortcut says Ticked even when the data server rejects the change. Add a **Quick Look** straight after the PATCH **Get Contents of URL** step and tick one item:

- **INVALID_ARGUMENT** or **Invalid JSON payload**: the request body is wrong. Use the **Text** and **File** body from step 12, and check the `Content-Type` header.
- **Document name … lacks "/"**: the ID is empty. In the first **Get Dictionary Value** inside the Repeat, make sure the key is the **Repeat Item** variable, selected with **Select Variable** rather than typed as text, and the dictionary is the **Items** variable. The next step must read `stringValue` from that **Dictionary Value**.
- **PERMISSION_DENIED**: check the Token header, as above.
- If it shows the item's ID with `on` and `w`, it worked. Open Morsel to see it ticked.

## How it works and limits

- Items ticked from the watch show as ticked in Morsel straight away, on both phones.
- On a list that feeds the Pantry, the Pantry is updated the next time Morsel is open on any phone.
- The shopping shortcut only shows items that aren't ticked yet. It shows the list as of the last time Morsel was open and the list changed.
- If a shortcut stops working, copy a new access code in Morsel and paste it over the old one in both shortcuts. This can happen after a Google password change, for example.
