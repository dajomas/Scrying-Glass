LOGIN = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Sign in — Scrying Glass</title>
  <link rel="icon" href="/static/favicon.ico" type="image/x-icon">
  <link rel="stylesheet" href="/static/glass-theme.css?v=2">
  <link rel="stylesheet" href="/static/login.css">
</head>
<body>
  <main>
  <form method="post">
    <h1>Scrying Glass <span class="sg-version" title="Scrying Glass version">v{{SG_VERSION}}</span></h1>

    <input
      name="username"
      placeholder="Username"
      required
      autofocus
    >

    <input
      name="password"
      type="password"
      placeholder="Password"
      required
    >

    <button>Sign in</button>

    {error}
  </form>
  </main>
</body>
</html>'''


from python.scrying_glass_version import brand as _brand  # noqa: E402

LOGIN = _brand(LOGIN)
