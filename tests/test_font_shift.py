"""
Test: changing font on disabled widget affects see() behavior.
"""
import tkinter as tk

root = tk.Tk()
root.withdraw()

reader = tk.Text(root, wrap=tk.WORD, width=80, height=25, font=("SimSun", 16))
content = "第一章 开端\n\n" + ("测试内容。" * 500) + "\n\n第二章 继续\n\n" + ("更多内容。" * 500)
reader.insert("1.0", content)
reader.configure(state=tk.DISABLED)
root.update()

# Scroll to a middle position
target = len(content) // 3
reader.configure(state=tk.NORMAL)
reader.see(f"1.0 + {target} chars")
reader.configure(state=tk.DISABLED)
root.update()

idx1 = reader.index("@0,0")
chars1 = reader.get("1.0", idx1)
print(f"After scroll to {target}: @0,0={idx1}, visible_chars={len(chars1)}")

# Now change font - this is what _apply_display_theme does while DISABLED
reader.configure(font=("SimSun", 20))
root.update()

idx2 = reader.index("@0,0")
chars2 = reader.get("1.0", idx2)
print(f"After font change:     @0,0={idx2}, visible_chars={len(chars2)}")
print(f"Shift: {len(chars1) - len(chars2)} chars (negative = scrolled up)")

# Now simulate restore: enable -> see -> disable
reader.configure(state=tk.NORMAL)
reader.see(f"1.0 + {target} chars")
reader.configure(state=tk.DISABLED)
root.update()

idx3 = reader.index("@0,0")
chars3 = reader.get("1.0", idx3)
print(f"After see() restore:   @0,0={idx3}, visible_chars={len(chars3)}")

root.destroy()
print("Done")
