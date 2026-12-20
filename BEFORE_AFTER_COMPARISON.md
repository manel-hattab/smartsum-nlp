# Before vs After: Code Changes

## Problem: Results Disappear on Rerun

### BEFORE (Broken) ❌

```python
# Button without key - causes conflicts
if st.button("Comparer toutes les méthodes", type="primary"):
    
    # Generate results
    methods = ["TextRank", "Lead-3", "TF-IDF", "mT5"]
    results = {}
    
    for method in methods:
        summary, duration = generate_summary(doc_data, method, n_sent)
        results[method] = {'summary': summary, 'duration': duration}
    
    # Display results INSIDE the if block
    # 🔴 PROBLEM: Results only visible during THIS rerun
    # On next interaction, this code doesn't execute → results vanish
    st.markdown("### Résultats")
    for method, result in results.items():
        st.write(f"{method}: {result['summary']}")
```

**What happens:**
1. User clicks button
2. Script reruns, button returns `True`
3. Results generate and display ✓
4. User clicks anything else (tab switch, another button)
5. Script reruns again, button returns `False`  
6. Results code doesn't execute → 💥 Everything disappears

---

### AFTER (Fixed) ✅

```python
# Button WITH unique key - no conflicts
if st.button("Comparer toutes les méthodes", type="primary", key="compare_methods_btn"):
    
    # Generate results  
    methods = ["TextRank", "Lead-3", "TF-IDF", "mT5"]
    results = {}
    
    for method in methods:
        summary, duration = generate_summary(doc_data, method, n_sent)
        results[method] = {'summary': summary, 'duration': duration}
    
    # 🟢 STORE in session_state - persists across reruns
    st.session_state.comparison_results = results

# Display results OUTSIDE the if block
# 🟢 Check if results exist in session_state
if 'comparison_results' in st.session_state and st.session_state.comparison_results:
    results = st.session_state.comparison_results
    
    # This code ALWAYS executes when results exist
    st.markdown("### Résultats")
    for method, result in results.items():
        st.write(f"{method}: {result['summary']}")
```

**What happens:**
1. User clicks button
2. Script reruns, button returns `True`
3. Results generate and store in `session_state` ✓
4. Display code executes (results exist) ✓
5. User clicks anything else
6. Script reruns, button returns `False`
7. Button code doesn't execute
8. **BUT** display code still executes (results still in `session_state`) ✓
9. Results remain visible! 🎉

---

## Key Differences

| Aspect | Before ❌ | After ✅ |
|--------|----------|---------|
| **Button Key** | None | `key="compare_methods_btn"` |
| **Result Storage** | Local variable `results` | `st.session_state.comparison_results` |
| **Display Location** | Inside `if st.button()` | Outside, with separate check |
| **Persistence** | Lost on next rerun | Survives all reruns |
| **Behavior** | Results vanish immediately | Results stay until cleared |

---

## Flow Diagram

### Before ❌

```
User Action
    ↓
Streamlit Reruns Script
    ↓
Is button clicked?
    ├─ YES → Generate & Display Results (this time only)
    └─ NO  → Skip everything → 💥 Results disappear
```

### After ✅

```
User Action  
    ↓
Streamlit Reruns Script
    ↓
Is button clicked?
    ├─ YES → Generate Results → Store in session_state
    └─ NO  → Skip generation
         ↓
Do results exist in session_state?
    ├─ YES → ✓ Display Results (always works)
    └─ NO  → Show empty state
```

---

## Summary Generation: Same Pattern

### Before ❌
```python
if st.button("Générer le résumé"):  # No key!
    summary, duration = generate_summary(...)
    st.info(summary)  # Disappears on next rerun
```

### After ✅
```python
if st.button("Générer le résumé", key="generate_summary_btn"):
    summary, duration = generate_summary(...)
    st.session_state.last_summary = summary  # Persist!
    st.session_state.last_summary_duration = duration

# Always display if exists
if 'last_summary' in st.session_state and st.session_state.last_summary:
    st.info(st.session_state.last_summary)  # Stays visible!
```

---

## Why This Matters

Streamlit reruns your entire script on **every interaction**:
- Click a button → rerun
- Change a slider → rerun  
- Switch tabs → rerun
- Type in input → rerun

Without `session_state`:
- Variables reset to initial values
- Computed results disappear
- User must redo everything

With `session_state`:
- Data persists across reruns
- Results stay visible
- App behaves like a normal web app

---

## The Complete Pattern

```python
# 1. Unique button key
if st.button("Action", key="unique_action_btn"):
    
    # 2. Do expensive computation
    result = expensive_function()
    
    # 3. Store in session_state
    st.session_state.my_result = result

# 4. Display from session_state (outside button condition)
if 'my_result' in st.session_state:
    st.write(st.session_state.my_result)
```

This pattern ensures:
✅ Results persist  
✅ No duplicate work  
✅ Smooth user experience  
✅ Expected web app behavior

---

**Conclusion**: The fix transforms a broken, unusable interface into a smooth, reliable application by properly managing Streamlit's state across reruns.
