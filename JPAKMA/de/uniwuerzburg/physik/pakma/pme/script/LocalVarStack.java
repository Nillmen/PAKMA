//
//  LocalVarStack.java
//  jpakma
//
//  Created by Stefan Schoenberger on Sun Jan 19 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.pme.script;

import java.util.*;


public class LocalVarStack {
    private final static int STACK_INCR = 256;
    private PASCLInterpreter interpreter;
    private Vector stack;
    private int tos;

    public LocalVarStack( PASCLInterpreter interpreter, int initialsize ) {
        this.interpreter = interpreter;
        stack = new Vector( initialsize, STACK_INCR );
        tos = 0;
    }

    public LocalVarStack( PASCLInterpreter interpreter ) {
        this( interpreter, STACK_INCR );
    }

    public synchronized void clear() {
        tos = 0;
        stack.clear();
    }

    public void enter( int size ) {
        int bottom = tos+1;
        tos += size+1;
        if ( tos>=stack.size() ) {
            stack.setSize( stack.size()+Math.max( STACK_INCR, size+1 ) );
        }
        stack.set( tos, new Integer( size ) );
        while ( bottom<tos )
            stack.set( bottom++, DataObj.NULL );
    }

    public void leave() {
        Object o = stack.get( tos );
        if ( o instanceof Integer ) {
            int size = ((Integer)o).intValue();
            int top = tos;
            tos -= size+1;
            while ( top>tos )
                stack.set( top--, null );
        }
    }

    public DataObj get( int id ) {
        try {
            return (DataObj)stack.get( tos-1-id );
        } catch ( Exception e ) {
            interpreter.fireEvent( new PASCLEvent( this,
                                                   PASCLEvent.RUNTIME_ERROR_EVENT,
                                                   "Stack read access out of bounds" ) );
            return DataObj.NULL;
        }
    }

    public void set( int id, DataObj obj ) {
        try {
            stack.set( tos-1-id, obj );
        } catch ( Exception e ) {
            interpreter.fireEvent( new PASCLEvent( this,
                                                   PASCLEvent.RUNTIME_ERROR_EVENT,
                                                   "Stack write access out of bounds" ) );
        }
    }
}
