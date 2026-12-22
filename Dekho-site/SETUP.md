# Dekho: Google sign-in setup (about 15 minutes)
1. supabase.com > New project (free). Copy Project URL and anon public key (Settings > API).
2. SQL Editor: run schema.sql.
3. Authentication > Providers > Google: enable. Create OAuth client at console.cloud.google.com (Web). Authorised redirect URI = the callback URL Supabase shows. Paste Client ID and Secret into Supabase.
4. Authentication > URL Configuration: Site URL = your Netlify address.
5. Put the URL and key in config.js, drag the folder to Netlify.
Until config.js has keys, the site works in guest mode (data stays on the device).
