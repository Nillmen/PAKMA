package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.Stack;

class TokenReader implements ScriptScanner {
    private PASCLScanner scanner;
    private Stack token;
    

    public TokenReader( PASCLScanner scanner ) {
        this.scanner = scanner;
        this.token = new Stack();
    }

    public Token nextToken() {
        if ( token.empty() )
            return scanner.nextToken();
        else
            return (Token)token.pop();
    }

    public Token ungetToken( Token t ) {
        token.push( t );
        return t;
    }

    public Token peekToken() {
        return ungetToken( nextToken() );
    }
}
