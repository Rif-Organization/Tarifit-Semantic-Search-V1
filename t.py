f = """
Text
"""

new = ""
for line in f.split("\n"):
    if line.strip() == "":
        continue
    if not line[0].isnumeric():
        new += line + "\n"
    
# remove all digits
new = ''.join([i for i in new if not i.isdigit()])

with open("cleaned_poem.txt", "w", encoding="utf-8") as file:
    file.write(new)
