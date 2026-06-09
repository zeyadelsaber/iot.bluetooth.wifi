# IoT Cloud Dashboard

Run locally:

```bash
pip install -r requirements.txt
set DEVICE_TOKEN=change-this-token
python app.py
```

Open:

```text
http://localhost:5000
```

For Render deployment, connect this repository as a Web Service. Render can use `render.yaml`, or you can set:

```text
Build Command: pip install -r requirements.txt
Start Command: gunicorn app:app
Environment Variable: DEVICE_TOKEN=iot12345
```

ESP8266 must use the same `DEVICE_TOKEN` and the public cloud URL in `CloudBridge.ino`.
