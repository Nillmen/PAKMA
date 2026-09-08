package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.Hashtable;
import java.util.LinkedList;
import java.util.Stack;


// da lokale Variablen inzwischen �ber einen Stack realisiert werden, ist der
// enterStackFrame()/leaveStackFrame()-Mechanismus hier ueberfluessig geworden.
// Bei Gelegenheit entfernen; er stoert nicht und beeinflusst auch die Laufzeit
// nicht... er ist nur ueberfluessig.

public class VarTable {
    protected final static int INITIAL_TABLE_SIZE = 64;
    protected PASCLInterpreter interpreter;
    protected Hashtable vars;
    protected LinkedList locals;

    public VarTable( PASCLInterpreter interpreter ) {
        this.interpreter = interpreter;
        vars = new Hashtable( INITIAL_TABLE_SIZE );
        locals = new LinkedList();
    }

    public VarEntry createVar( String name ) {
        VarEntry var = (VarEntry)vars.get( name );
        if ( var==null )
            vars.put( name, var = new Var( name ) );
        return var;
    }

    public VarEntry createConst( String name ) {
        VarEntry var = (VarEntry)vars.get( name );
        if ( var==null )
            vars.put( name, var = new Const( name ) );
        return var;
    }

    public boolean isDefined( String name ) {
        return vars.containsKey( name );
    }

    public boolean isConst( String name ) {
        VarEntry var = (VarEntry)vars.get( name );
        if ( var==null )
            return false;
        else
            return var.isConst();
    }

    // --------------------------------------------------------------

    private int frameCounter = 0;

    public void enterStackFrame() {
        frameCounter++;
        locals.add( null );
    }    

    public void leaveStackFrame() {
        frameCounter--;
        while ( !locals.isEmpty() ) {
            Object o = locals.removeLast();
            if ( o==null )
                break;
            ((VarEntry)o).popInstance();
        }
    }

    public int getStackFrame() {
        return frameCounter;
    }

    public VarEntry createLocalVar( String name ) {
        return createLocalVar( createVar( name ) );
    }

    public VarEntry createLocalVar( VarEntry var ) {
        if ( var.pushInstance( getStackFrame() ) )
            locals.add( var );
        return var;
    }

    public abstract static class VarEntry {
        protected String name;
        protected DataObj data;

        public VarEntry( String name ) {
            this.name = name;
            this.data = DataObj.NULL;
        }

        public String getName() {
            return name;
        }

        public DataObj getData() {
            return data;
        }

        public void setData( DataObj data ) {
            this.data = data;
        }

        public boolean isConst() {
            return false;
        }

        protected boolean pushInstance( int level ) {
            return false;
        }

        protected void popInstance() {
        }
    }

    public static class Var extends VarEntry {
        protected Stack stack;
        protected int level;

        public Var( String name ) {
            super( name );
            this.stack = null;
            this.level = 0;
        }

        protected boolean pushInstance( int level ) {
            if ( this.level==level )
                return false;
            else {
                if ( stack==null )
                    stack = new Stack();
                stack.push( new VarStackFrame( this.level, data ) );
                this.level = level;
                this.data = DataObj.NULL;
                return true;
            }
        }

        protected void popInstance() {
            try {
                VarStackFrame vsf = (VarStackFrame)stack.pop();
                level = vsf.getLevel();
                data = vsf.getData();
            } catch ( Exception e ) {
                data = DataObj.NULL;
            }
        }

        protected static class VarStackFrame {
            private int level;
            private DataObj data;

            public VarStackFrame( int level, DataObj data ) {
                this.level = level;
                this.data = data;
            }

            public int getLevel() {
                return level;
            }

            public DataObj getData() {
                return data;
            }
        }
    }

   public class Const extends VarEntry {
        protected boolean assigned = false;

        public Const( String name ) {
            super( name );
        }

        public void setData( DataObj data ) {
            if ( assigned ) {
                interpreter.fireEvent( new PASCLEvent( this,
                                         PASCLEvent.RUNTIME_ERROR_EVENT,
                                         "assignment to constant '"
                                         +getName()+"' rejected" ) );
            } else {
                super.setData( data );
                assigned = true;
            }
        }

        public boolean isConst() {
            return true;
        }
    }
}

