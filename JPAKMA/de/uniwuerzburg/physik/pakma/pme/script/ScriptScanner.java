package de.uniwuerzburg.physik.pakma.pme.script;


/**
 * Interface ScriptScanner
 *
 * @version $Revision: 1.3 $
 **/


public interface ScriptScanner {
    public final static char T_UNDEF = (char)-1;
    public final static char T_EOF = 0;
    public final static char T_EOS = 1;
    public final static char T_REAL = 2;
    public final static char T_INTEGER = 3;
    public final static char T_IDENT = 4;
    public final static char T_STRING = 5;

    public Token nextToken();
}
