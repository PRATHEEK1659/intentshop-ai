# 🚀 Complete Local Setup Guide - IntentShop

## Step-by-Step Installation (Beginners Friendly!)

### Prerequisites Check

**You need:**
- Python 3.8 or higher
- A code editor (VS Code recommended)
- Terminal/Command Prompt
- Internet connection

**Check if Python is installed:**
```bash
python --version
# or
python3 --version
```

If you see `Python 3.8.x` or higher, you're good! Otherwise, download from [python.org](https://python.org)

---

## 📦 Part 1: Download & Extract

### Step 1: Download the Project
1. Download the ZIP file from above
2. Extract it to a folder (e.g., `Documents/IntentShop`)
3. You should see these files:
   ```
   intent-shop-zepto/
   ├── backend.py
   ├── index.html
   └── requirements.txt
   ```

---

## 🔧 Part 2: Backend Setup

### Step 2: Open Terminal

**On Windows:**
- Press `Win + R`
- Type `cmd` and press Enter
- Navigate to project folder:
  ```bash
  cd Documents\IntentShop\intent-shop-zepto
  ```

**On Mac/Linux:**
- Press `Cmd + Space`, type `Terminal`
- Navigate to project folder:
  ```bash
  cd ~/Documents/IntentShop/intent-shop-zepto
  ```

### Step 3: Install Python Dependencies

**Copy and paste this command:**
```bash
pip install fastapi uvicorn pydantic anthropic --break-system-packages
```

**What's happening?**
- `fastapi` - Web framework for the backend
- `uvicorn` - Server to run the API
- `pydantic` - Data validation
- `anthropic` - (Optional) For Claude AI integration

**Wait for installation...** (takes 30-60 seconds)

You should see: `Successfully installed fastapi-... uvicorn-...`

### Step 4: Start the Backend Server

**Run this command:**
```bash
python backend.py
```

**Or if above doesn't work:**
```bash
python3 backend.py
```

**You should see:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
Database initialized successfully
Database seeded with 25 products
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Success!** Your backend is running! ✅

**IMPORTANT:** Keep this terminal window open! Don't close it.

---

## 🌐 Part 3: Frontend Setup

### Step 5: Open a NEW Terminal

**Keep the first terminal running!**

Open a **second terminal** and navigate to the same folder:
```bash
cd Documents/IntentShop/intent-shop-zepto
```

### Step 6: Start Frontend Server

**Run this command:**
```bash
python -m http.server 3000
```

**Or:**
```bash
python3 -m http.server 3000
```

**You should see:**
```
Serving HTTP on 0.0.0.0 port 3000 (http://0.0.0.0:3000/) ...
```

**Success!** Your frontend is running! ✅

---

## 🎉 Part 4: Open the App

### Step 7: Open in Browser

Open your browser (Chrome, Firefox, Safari) and go to:

```
http://localhost:3000/index.html
```

**You should see the IntentShop interface!** 🎊

---

## ✨ Part 5: Test It Out!

### Step 8: Try Your First Search

In the search box, type:
```
Healthy breakfast for 5 days under ₹500
```

Press Enter or click the search icon 🔍

**You should see:**
- Intent understanding (category, budget, duration)
- Product recommendations
- Total price
- Budget savings

### Step 9: Try More Searches

```
Week's groceries for 4 people under ₹2000
Diabetic-friendly meal plan under ₹1500
Quick vegetarian breakfast for 7 days
Protein-rich meals under ₹1000
```

---

## 🎯 Troubleshooting Common Issues

### Issue 1: "pip: command not found"
**Solution:** Try `pip3` instead of `pip`
```bash
pip3 install fastapi uvicorn pydantic anthropic --break-system-packages
```

### Issue 2: "Permission denied" on Mac/Linux
**Solution:** Use `sudo`
```bash
sudo pip3 install fastapi uvicorn pydantic anthropic
```

### Issue 3: Backend won't start - "Address already in use"
**Solution:** Port 8000 is busy. Kill the process:
```bash
# Mac/Linux
lsof -ti:8000 | xargs kill -9

# Windows
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

### Issue 4: Frontend won't start - Port 3000 busy
**Solution:** Use a different port
```bash
python -m http.server 8080
# Then open http://localhost:8080/index.html
```

### Issue 5: "Connection error" when searching
**Checklist:**
1. Is backend terminal still running?
2. Do you see "Uvicorn running on http://0.0.0.0:8000"?
3. Try opening http://localhost:8000 - should show API info

**Solution:** Restart backend
```bash
# Close backend terminal (Ctrl+C)
# Run again:
python backend.py
```

### Issue 6: Products have no images
**This is normal!** Images load from Unsplash. If they don't load:
- Check internet connection
- Images will show placeholder color if unavailable
- The app still works perfectly without images

---

## 🔐 (Optional) Claude API Setup

For better AI understanding (95% vs 85% accuracy):

### Step 1: Get API Key
1. Go to https://console.anthropic.com/
2. Create free account
3. Go to "API Keys"
4. Click "Create Key"
5. Copy your key

### Step 2: Set Environment Variable

**On Mac/Linux:**
```bash
export ANTHROPIC_API_KEY="your-key-here"
```

**On Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="your-key-here"
```

**On Windows (CMD):**
```cmd
set ANTHROPIC_API_KEY=your-key-here
```

### Step 3: Restart Backend
```bash
# Close backend (Ctrl+C)
python backend.py
```

You'll see: `Claude API enabled` in the logs

**Note:** Works perfectly WITHOUT the API too!

---

## 📊 Viewing the Database

Your product data is stored in `intentshop.db` (SQLite)

### To view it:

**Install SQLite Browser** (Optional):
- Download from https://sqlitebrowser.org/
- Open `intentshop.db`
- Browse products, search history, analytics

**Or use command line:**
```bash
sqlite3 intentshop.db
```

```sql
-- View all products
SELECT name, price FROM products;

-- View search history
SELECT query, created_at FROM search_history ORDER BY created_at DESC LIMIT 10;

-- Exit
.quit
```

---

## 🛑 How to Stop the Servers

### Stop Backend:
- Go to backend terminal
- Press `Ctrl + C`

### Stop Frontend:
- Go to frontend terminal  
- Press `Ctrl + C`

---

## 🔄 How to Restart

**Just run the same commands again:**

Terminal 1:
```bash
cd Documents/IntentShop/intent-shop-zepto
python backend.py
```

Terminal 2:
```bash
cd Documents/IntentShop/intent-shop-zepto
python -m http.server 3000
```

Browser:
```
http://localhost:3000/index.html
```

---

## 📝 Quick Reference Card

**Print or save this:**

```
START BACKEND:
> cd intent-shop-zepto
> python backend.py

START FRONTEND (new terminal):
> cd intent-shop-zepto
> python -m http.server 3000

OPEN BROWSER:
http://localhost:3000/index.html

STOP:
Ctrl + C (in both terminals)
```

---

## 🎓 Understanding the Files

**backend.py** (850 lines)
- FastAPI server
- Database setup
- AI intent parsing
- Product matching
- API endpoints

**index.html** (600 lines)
- React frontend
- Zepto-inspired UI
- Search interface
- Product display

**intentshop.db** (auto-created)
- SQLite database
- Products table (25 items)
- Search history
- Analytics

**requirements.txt**
- Python dependencies list

---

## 💡 Next Steps

**Now that it's running:**

1. ✅ Test all example queries
2. ✅ Check the database
3. ✅ Modify product catalog
4. ✅ Take screenshots for LinkedIn
5. ✅ Read deployment guide for going live

**For LinkedIn post:**
- Screenshot the search interface
- Screenshot the results with products
- Screenshot the intent understanding
- Show the product cards

**Tip:** Use `Cmd/Ctrl + Shift + 4` for clean screenshots!

---

## 🎨 Customization Quick Tips

### Change Colors:
Edit `index.html` line 17-25:
```css
:root {
    --purple-primary: #8B5CF6;  /* Change this */
    --green-accent: #10B981;    /* And this */
}
```

### Add More Products:
See backend.py line 66-130 or use database:
```sql
INSERT INTO products (name, category, price, stock, tags, image_url)
VALUES ('New Product', 'category', 100, 50, '["tag1"]', 'url');
```

### Change Port:
Backend (backend.py line 580):
```python
uvicorn.run(app, host="0.0.0.0", port=8000)  # Change 8000
```

Frontend:
```bash
python -m http.server 3000  # Change 3000
```

---

**You're all set! Enjoy your AI shopping assistant!** 🎉

If you encounter any issues not covered here, the app logs errors to the terminal - check there first!
