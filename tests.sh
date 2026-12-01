#!/bin/sh
# asciibox cli require quickjs, let the user override the command if needed
BOX=${BOX:-qjs -m index.html}

fail=0
t() { # t <name> <expected-file> <actual output via stdin>
	if diff -u "$2" - >/tmp/asciibox-diff.$$; then echo "ok   $1"
	else echo "FAIL $1"; cat /tmp/asciibox-diff.$$; fail=1; fi
	rm -f /tmp/asciibox-diff.$$
}

# check that *.ok.txt are valid (input|parse|draw == input)
for ok in tests/*.ok.txt; do
	$BOX parse < "$ok" 2>/dev/null | $BOX draw 2>/dev/null | t "$ok" "$ok"
done

# check that *.in.txt match expected output (input|parse|draw == output)
for in in tests/*.in.txt; do
	out="${in%.in.txt}.out.txt"
	$BOX parse < "$in" 2>/dev/null | $BOX draw 2>/dev/null | t "$in" "$out"
done

# check that `check` reports the expected errors on *.bad.txt (stderr == *.err.txt)
for bad in tests/*.bad.txt; do
	err="${bad%.bad.txt}.err.txt"
	$BOX check < "$bad" 2>&1 >/dev/null | t "$bad" "$err"
done

# check the parse JSON itself (inner .text, link vertices) for *.parse.json (parse < *.ok.txt == *.parse.json)
for js in tests/*.parse.json; do
	src="${js%.parse.json}.ok.txt"
	$BOX parse < "$src" 2>/dev/null | t "$js" "$js"
done

exit $fail
