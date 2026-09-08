Kompilieren von JPAKMA
----------------------

Mit Make:

make clean ; make


Unter Windows:

Es liegen veraltete Batch-Dateien bei: j.bat zum Erstellen des jar-Files,
m.bat rein zum Kompilieren und r.bat zum Starten von JPAKMA.


Ausfuehren von JPAKMA
---------------------

java -jar jpakma.jar

Im Debugmodus - der Objektinspektor ist dann verfuegbar:

java -jar jpakma.jar --debug

Beim Starten kann eine Projektdatei mit angegeben werden:

java -jar jpakma.jar test.pap


Dokumentation
-------------

http://didaktik.physik.uni-wuerzburg.de/~sschoen/jpakma/
