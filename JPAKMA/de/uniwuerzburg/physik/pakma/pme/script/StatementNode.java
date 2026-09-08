package de.uniwuerzburg.physik.pakma.pme.script;

import java.io.StringWriter;

public class StatementNode extends ScriptNode {
    private final static int CAPACITY_INCREMENT = 8;
    private ScriptNode[] stmts = null;
    private int stmtsCount = 0;
    private LoopScriptNode loop;

    public StatementNode() {
        this( null );
    }

    public StatementNode( LoopScriptNode loop ) {
        setLoop( loop );
    }

    public void setLoop( LoopScriptNode loop ) {
        this.loop = loop;
    }

    public boolean addArg( int idx, ScriptNode arg ) {
        if ( arg!=null ) {
            if ( idx>=0 )
                add( idx, arg );
            else
                add( stmtsCount, arg );
            return true;
        } else
            return false;
    }

    protected synchronized void add( int idx, ScriptNode node ) {
        if ( idx<0 )
            return;
        if ( stmts==null || idx>=stmts.length ) {
            ScriptNode[] tmp = new ScriptNode[idx+CAPACITY_INCREMENT];
            if ( stmts!=null )
                for ( int i=0; i<stmtsCount; i++ )
                    tmp[i] = stmts[i];
            stmts = tmp;
        }
        if ( idx>=stmtsCount )
            stmtsCount = idx+1;
        stmts[idx] = node;
    }

    protected ScriptNode getArg( int idx ) {
        if ( stmts!=null && idx>=0 && idx<stmtsCount )
            return stmts[idx];
        else
            return ScriptNode.NULL;
    }

    public int getArgCount() {
        return stmtsCount;
    }

    public boolean isConst() {
        return false;
    }

    public DataObj eval() {
        DataObj retval = DataObj.NULL;

        if ( loop==null )
            for ( int i=0; i<stmtsCount; i++ )
                retval = stmts[i].eval();
        else
            for ( int i=0; i<stmtsCount; i++ ) {
                if ( loop.breakOccured() )
                    break;
                retval = stmts[i].eval();
            }

        return retval;
    }

    public String toString() {
        StringWriter s = new StringWriter();
        try {
            s.write( "BEGIN\n" );
            for ( int i=0; i<stmtsCount; i++ ) {
                s.write( stmts[i].toString() );
                s.write( "\n" );
            }
            s.write( "END" );
            s.close();
        } catch ( Exception e ) {
            return "<?>\n";
        }
        return s.toString();
    }
}

