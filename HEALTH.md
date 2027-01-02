# Steps from Apple Health in Morsel

A web app can't read Apple Health itself, so a shortcut in Apple's **Shortcuts** app reads your steps and sends them to Morsel. They show at the top of the Diary, and only you can see them.

If you already have the **Morsel calories** shortcut from the [Apple Watch instructions](WATCH.md), touch and hold it, tap **Duplicate**, rename the copy **Morsel steps**, and delete everything after step 5 (the `Uid` variable). Then go to part 2.

## 1. Sign in to Morsel

In Morsel, go to **More → Apple Health steps → Copy access code**. The code lets the shortcut read and change your Morsel data. Only paste it into Shortcuts on your own iPhone, and don't share it.

In Shortcuts, tap **+** and name the shortcut **Morsel steps**. Add these actions in order:

1. **Text**: paste your access code.
2. **Get Contents of URL**
   - URL: `https://securetoken.googleapis.com/v1/token?key=AIzaSyAL8q6zsXIHjBFjcCW4Tg2YIIWYtMapOKw`
   - Method: **POST**.
   - Request Body: **Form**, with two **Text** fields:
     - `grant_type` = `refresh_token`
     - `refresh_token` = the **Text** variable from step 1.
3. **Set Variable**: name it `Auth`.
4. **Get Dictionary Value**: Get **Value** for `id_token` in **Auth**. Then **Set Variable**: name it `Token`.
5. **Get Dictionary Value**: Get **Value** for `user_id` in **Auth**. Then **Set Variable**: name it `Uid`.

## 2. Read today's steps

6. **Find Health Samples**
   - Type is **Steps**.
   - Add a filter: **Start Date** **is today**.
   - Add another filter: **Source** **is** your Apple Watch, or your iPhone if you don't wear a watch. Don't skip this: without it, steps counted by both are added together and the total is too high.
   - Group By: **Day**.
7. **Calculate Statistics**: the **Sum** of **Health Samples**.
8. **Set Variable**: name it `Steps`.
9. **Format Date**
   - Date: **Current Date**.
   - Date Format: **Custom**.
   - Format string: `yyyy-MM-dd`.
10. **Set Variable**: name it `Day`.

## 3. Send them to Morsel

11. **Text**: type this on one line, then replace `DAY` with the **Day** variable and `STEPS` with the **Steps** variable. Keep the quote marks around them.

    `{"fields":{"k":{"stringValue":"steps"},"date":{"stringValue":"DAY"},"n":{"stringValue":"STEPS"}}}`

12. **Get Contents of URL**
    - URL: `https://firestore.googleapis.com/v1/projects/recipefoodlogginggroceriesapp/databases/(default)/documents/data/users/`, then the **Uid** variable, then `/steps-`, then the **Day** variable. There are no spaces anywhere in the URL.
    - Method: **PATCH**.
    - Headers:
      - `Authorization` = `Bearer `, with a space after it, then the **Token** variable.
      - `Content-Type` = `application/json`
    - Request Body: **File**, then choose the **Text** from step 11.

Run it once with the play button. Allow it to read Steps and to connect to the two addresses, choosing **Always Allow** where offered. Then open Morsel: your steps should be at the top of the Diary. Check the number against the Health app.

## 4. Make it run by itself

In Shortcuts, open the **Automation** tab and tap **+**.

- **App**: choose an app you open many times a day, such as Messages, then **Is Opened** and **Run Immediately**. Turn off **Notify When Run** if it's offered. Then choose **Morsel steps**.

This works better than a set time, because iOS doesn't let shortcuts read Health while the iPhone is locked.

You can also say "Siri, Morsel steps" to send them straight away.

## Limits

- Morsel shows your steps as of the last time the shortcut ran. Steps taken after the last run of the day aren't added later.
- The Health app combines your iPhone and Apple Watch without counting steps twice. The shortcut counts one of them, so its total can be a little lower, for example if you walk with your phone while the watch is charging.
- If the shortcut stops working, copy a new access code in Morsel and paste it over the old one.

## If no steps show in Morsel

Add a **Quick Look** action after step 12 and run the shortcut:

- **It shows `k`, `date` and `n`**: it worked. Check that `date` is today and looks like `2027-01-31`, then close and reopen Morsel.
- **INVALID_ARGUMENT** or **Invalid JSON payload**: check the text in step 11, including the curly quotes. They must be straight quotes: `"` not `“`.
- **PERMISSION_DENIED**: Morsel's database doesn't know it's you, or thinks you're someone else, or the web address is wrong. Check these:
  - **Day** looks like `2027-01-31`. A date with slashes breaks the web address and gives this error. In step 9 the format must be **Custom** and `yyyy-MM-dd`, and step 10 must use **Formatted Date**.
  - In step 12 there is a header with the key `Authorization`, and its value is `Bearer `, a space, then the **Token** variable. An empty **Token** gives this error too, so check that step 4 gets `id_token` from **Auth**.
  - The web address in step 12 has the **Uid** variable between `/users/` and `/steps-`, with no space on either side of it. Check that step 5 gets `user_id` from **Auth**, not from Token.
- **UNAUTHENTICATED**: the header is there but its value is wrong. Check that there's a space after `Bearer` and that **Token** comes from `id_token`.
- **lacks a collection id**: **Uid** is empty. Check step 5.
