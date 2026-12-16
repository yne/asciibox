%.vsix: extension
	cp package.json index.html $<
	zip -r $@ $<
clean:; rm extension *.vsix
extension:; mkdir $@