source = list("host.name" + "/path/%20test/")
pos = 0
while pos < len(source):
    if source[pos] == "%":
        hex = source[pos+1] + source[pos+2]
        try:
            char = chr(int(hex, 16))
            source[pos : pos+3] = list(char)
        except Exception:
            source.insert(pos + 1, "25")
    pos += 1


print("".join(source))