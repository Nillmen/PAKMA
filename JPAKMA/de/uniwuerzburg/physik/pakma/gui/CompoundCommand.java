package de.uniwuerzburg.physik.pakma.gui;

import java.util.*;


/**
 * CompoundCommand ist die Basisklasse von Kommandos, die w�hrend
 * ihrer Ausf�hrung einen Teil ihrer Arbeit an andere Kommandos
 * delegieren. 
 *
 * @version $Revision: 1.2 $
 **/

public abstract class CompoundCommand extends Command {
	private CommandProcessor processor = null;
    private Vector cmds;

    public CompoundCommand() {
        cmds = new Vector();
    }

    public boolean execute( CommandProcessor processor ) {
        this.processor = processor;
        if ( isDone() )
             return false;
        else {
            doIt();
            for ( int i=0; i<cmds.size(); i++ )
                ((Command)cmds.get( i )).execute( processor );
            return done = true;
        }
    }

    public boolean undo( CommandProcessor processor ) {
        this.processor = processor;
        if ( isDone() ) {
            for ( int i=0; i<cmds.size(); i++ )
                ((Command)cmds.get( i )).undo( processor );
            undoIt();
            done = false;
            return true;
        } else
            return false;
    }

    protected void add( Command cmd ) {
        cmds.add( cmd );
    }

    abstract public String getDescription();
    abstract protected void doIt();
    abstract protected void undoIt();
}
