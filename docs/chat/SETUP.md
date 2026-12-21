# Threadline cloud edition — independent Spark project

This mobile-friendly Firebase web edition is separate from the tested Python/Flask-SocketIO/SQLite internship project. It is not a replacement for its Python task. Hosting: existing OIBSIP GitHub Pages /chat/ path. Backend: Firebase Authentication and Firestore. No paid services or server required for this edition.

## Activation (project owner must do this once)

1. In https://console.firebase.google.com/ create a NEW project solely for Threadline (not my-business-fbd72). Keep Spark, do not enable billing or Analytics. 
2. Create a default Firestore Standard database in production mode, in a suitable nearby supported region. Enable Authentication > Sign-in method > Email/password. Set a minimum password length of 12 if supported by your policy. Add adityambb.github.io to authorized domains.
3. Publish the exact rules in this folder's firestore.rules in the NEW project's Firestore Rules tab. Never use test-mode open rules. Never publish these rules in My-Business.
4. Register a Web app in Project settings and copy ONLY the public Web SDK firebaseConfig (apiKey, authDomain, projectId, appId, optionally other public Web SDK fields) into firebase-config.js. Do not upload Admin SDK credentials, private keys or real chat data. Ensure the ID is not my-business-fbd72.
5. Verify the site https://adityambb.github.io/OIBSIP/chat/ after GitHub Pages deploys. Register two separate test accounts, verify email, copy their UID invite codes and exchange messages. Check a third test account is denied direct reads, lists, message sends and forged membership changes. Verify persistence on separate devices, email verification, message deletion, logout and connection loss. The cloud version is unverified until a real Firebase project is provisioned and these checks pass.

## Privacy
Verified accounts only. Rooms contain two immutable member UIDs, and only the intended recipient may accept an invitation. Messages can be read and sent only by accepted members. No public room discovery, no email directory, no media attachments. Each sender can delete their own message; other participant messages cannot be deleted via normal client. The owner can access or delete data through Firebase Console. Firebase transport and provider-managed storage encryption do not constitute end-to-end encryption. Do not use for sensitive messages until reviewed. Users can copy or screenshot messages.

## Free quota and cleanup
Check the NEW project's Firestore Usage tab for actual stored data, reads, writes and deletes. Standard Spark free quota is 1 GiB storage, 50k reads/day, 20k writes/day, 20k deletes/day, 10 GiB outbound/month. Daily operation allowances reset separately; deleting history frees storage but does not reset operation counts. Rules-dependent reads and reconnects consume quota too. App loads at most 50 conversations and 100 recent messages per active chat, stores only text <=1000 chars per message. These query limits are not global usage caps. No automatic quota monitoring or automatic deletion is enabled. Monitor the usage tab and intervene around 80% of storage (0.8 GiB). Do not enable Blaze without explicit approval.
 
To erase all Threadline chat data when explicitly requested: verify the project ID is the dedicated Threadline project, obtain confirmation that every participant's message history will be permanently lost, optionally make an authorized secure backup, and use Firebase Console to recursively delete the top-level rooms collection including all messages subcollections. Verify there are no remaining room/message documents. Deleting a room document alone does NOT delete subcollections. Do not delete My-Business data or other projects. Authentication users remain unless separately authorized. Large deletes may hit daily quota and have to be spread over multiple days. Verify storage usage after metrics update. No guaranteed free space for other projects is needed: each eligible Firebase project has its own free database quota, subject to Google limits.
 
Reference: https://firebase.google.com/docs/firestore/quotas and https://firebase.google.com/docs/firestore/manage-data/delete-data.
