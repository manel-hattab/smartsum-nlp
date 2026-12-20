# 🚀 SmartSum - Quick Start Guide

## Launch the Application

```bash
streamlit run app/smartsum_app.py
```

---

## 📝 Feature 1: Generate Summary

1. **Upload** a PDF or TXT document (sidebar)
2. Go to **"Résumé Automatique"** tab
3. Select method: **TextRank (Recommandé)** ⚡
4. Set number of sentences: **3**
5. Click **"Générer le résumé"**
6. ✓ View summary with statistics

**Result persists** - switch tabs and come back, it's still there!

---

## ❓ Feature 2: Ask Questions

1. With document loaded, go to **"Question Answering"** tab
2. Wait for "✓ Document indexé" message (~3-5 seconds)
3. Type your question: `Quel est le sujet principal ?`
4. Click **"Rechercher"**
5. ✓ View answer with confidence and sources

**Ask more questions** - all answers stay in history!

**Example questions:**
- Qui est l'auteur ?
- Quelle est la date ?
- Quel est l'objectif principal ?
- Combien de chapitres ?

**Clear history** anytime with the button.

---

## ⚖️ Feature 3: Compare Methods

1. Go to **"Comparaison des Méthodes"** tab
2. Set sentences: **3**
3. Click **"Comparer toutes les méthodes"**
4. Wait ~5-30 seconds (mT5 takes longest)
5. ✓ View 4 results side-by-side with timings

**Results persist** - freely switch between tabs!

---

## 💡 Tips

### Speed
- **TextRank** = instant (<0.1s) ⚡
- **Lead-3** = instant (<0.1s) ⚡
- **TF-IDF** = instant (<0.1s) ⚡
- **mT5** = slow (5s-30min) 🐢

### Best Practices
1. Start with TextRank for quick results
2. Use mT5 only for final, high-quality summary
3. Ask specific, factual questions for QA
4. Compare methods to see differences

### Document Switch
- Click **"🔄 Nouveau document"** in sidebar
- Previous results automatically clear
- Ready for new document

---

## ✅ Verification

After uploading a document, verify:
- [ ] Document info shows (phrases, chars, mots)
- [ ] All 3 tabs visible and clickable
- [ ] Summary generates and stays visible
- [ ] Comparison runs and shows 4 results
- [ ] QA indexes and answers questions
- [ ] All results persist when switching tabs

---

## 🆘 Troubleshooting

**Problem**: "Document indexé" takes forever
- **Solution**: First question loads QA model (~10-20s), then fast

**Problem**: mT5 very slow
- **Solution**: This is expected on CPU. Use TextRank instead.

**Problem**: QA not working
- **Check**: transformers version should be 4.44.2
  ```bash
  pip show transformers
  ```

**Problem**: Results disappear
- **Solution**: This was the bug - now fixed! Shouldn't happen.
  If it does, check you're running the latest app/smartsum_app.py

---

## 📊 Expected Performance

| Method | Time | Quality | Use Case |
|--------|------|---------|----------|
| TextRank | <0.1s | Good | ⭐ **Default choice** |
| Lead-3 | <0.1s | Fair | Simple docs |
| TF-IDF | <0.1s | Good | Keyword-heavy docs |
| mT5 | 2s-30min | Best | Final high-quality summary |

---

## 🎯 Workflow Example

```
1. Upload: data/Plycopie.pdf
   ↓
2. Quick Summary (Tab 1):
   - TextRank, 3 sentences
   - View in 2 seconds ✓
   ↓
3. Ask Questions (Tab 2):
   - "Quel est le sujet ?"
   - "Qui est l'auteur ?"
   - View answers with sources ✓
   ↓
4. Compare Methods (Tab 3):
   - Run comparison
   - See all 4 methods
   - Compare quality vs speed ✓
   ↓
5. Final Summary (Tab 1):
   - Switch back to Tab 1
   - Try mT5 for best quality
   - Wait patiently... ✓
```

---

## 📁 Test Documents

**Included:**
- `data/Plycopie.pdf` - Course material (good for testing)

**Works with:**
- Any PDF file
- Any TXT file
- French or English content

---

**Ready to go!** 🚀

Just run: `streamlit run app/smartsum_app.py`
