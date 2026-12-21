from notes import add_note, find_notes

add_note(8, "Sharma ji pays after harvest, give him 15 extra days")
add_note(8, "Sharma ji fasal ke baad paise deta hai")
add_note(8, "Cricket match is on Sunday evening")

print(find_notes(8, "When does Sharma ji usually pay?"))   # has notes
print(find_notes(15, "When does Rohan usually pay?"))     # Rohan: no notes