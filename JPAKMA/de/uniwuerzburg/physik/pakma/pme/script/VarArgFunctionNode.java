package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.Vector;
import java.util.Enumeration;
import java.io.StringWriter;

public abstract class VarArgFunctionNode extends FunctionNode {
    private Vector args = new Vector();

    public int getArgCount() {
        return args.size();
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg!=null ) {
            if ( idx>=0 )
                args.add( idx, arg );
            else
                args.add( arg );
            return true;
        } else
            return false;
    }

    protected ScriptNode getArg( int idx ) {
        if ( idx<0 || idx>=args.size() )
            return ScriptNode.NULL;
        else
            return (ScriptNode)args.get( idx );
    }

    protected void evalArg( ScriptNode node ) {
    }

    public DataObj eval() {
        for ( Enumeration e = args.elements(); e.hasMoreElements(); )
            evalArg( ((ScriptNode)e.nextElement()) );
        return DataObj.NULL;
    }

    public String toString() {
        StringWriter s = new StringWriter();
        try {
            s.write( getName()+"(" );
            for ( Enumeration e = args.elements(); e.hasMoreElements(); ) {
                s.write( ((ScriptNode)e.nextElement()).toString() );
                if ( e.hasMoreElements() )
                    s.write( ", " );
            }
            s.write( ")" );
            s.close();
        } catch ( Exception e ) {
            return super.toString();
        }
        return s.toString();
    }
}

