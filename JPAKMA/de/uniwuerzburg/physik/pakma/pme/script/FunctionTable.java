package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;

public abstract class FunctionTable {
    protected Hashtable table;
    protected PASCLInterpreter interpreter;

    public FunctionTable( PASCLInterpreter interpreter ) {
        this.interpreter = interpreter;
        table = new Hashtable();
        setupFunctionTable();
    }

    protected void setupFunctionTable() {
    }

    public PASCLInterpreter getInterpreter() {
        return interpreter;
    }

    public boolean add( FunctionNode userfunc ) {
        if ( table.containsKey( userfunc.getName() ) )
            return false;
        put( userfunc );
        return true;
    }

    protected void put( String ident, FunctionNode func ) {
        table.put( ident, func );
    }

    protected void put( FunctionNode func ) {
        table.put( func.getName(), func );
    }

    public FunctionNode get( String ident ) {
        return (FunctionNode)table.get( ident );
    }

    public FunctionNode create( String ident ) {
        FunctionNode fn = get( ident );
        if ( fn==null )
            return null;

        try {
            FunctionNode f = (FunctionNode)fn.getClass().newInstance();
            f.attach( this );
            return f;
        } catch ( Exception e ) {
            return null;
        }
    }
}
