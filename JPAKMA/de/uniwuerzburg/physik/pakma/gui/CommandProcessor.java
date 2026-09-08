package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;


/**
 * Describe class <code>CommandProcessor</code> here.
 *
 * @version $Revision: 1.4 $
 * @see Command
 **/
public class CommandProcessor {
    protected Stack cmdUndo, cmdRedo;
    protected int depth;

    public CommandProcessor() {
        cmdUndo = new Stack();
        cmdRedo = new Stack();
        depth = 10;
    }

    public synchronized void clear() {
        cmdUndo.clear();
        cmdRedo.clear();
    }

    protected void saveCmd( Command cmd ) {
        if ( cmdUndo.size()>=depth )
            cmdUndo.remove( 0 );
        cmdUndo.push( cmd );
    }

    public boolean execute( Command cmd ) {
        boolean done = cmd.execute( this );
        if ( done && cmd.isRevertible() ) {
            cmdUndo.push( cmd );
            // nicht richtig, aber besser als nix
            cmdRedo = new Stack();
        }
        return done;
    }

    public void undo() {
        if ( !cmdUndo.empty() ) {
            ((Command)(cmdUndo.peek())).undo( this );
            cmdRedo.push( cmdUndo.pop() );
        }
    }

    public void redo() {
        if ( !cmdRedo.empty() ) {
            ((Command)(cmdRedo.peek())).execute( this );
            cmdUndo.push( cmdRedo.pop() );
        }
    }

    protected Vector getDescriptions( Stack stack ) {
        Vector items = new Vector();
        Iterator i = stack.iterator();
        while ( i.hasNext() ) {
            Command c = (Command)i.next();
            items.add( c.getDescription() );
        }
        return items;
    }

    public Vector getUndoEntries() {
        return getDescriptions( cmdUndo );
    }

    public Vector getRedoEntries() {
        return getDescriptions( cmdRedo );
    }

    public int undoCount() {
        return cmdUndo.size();
    }

    public int redoCount() {
        return cmdRedo.size();
    }
}
