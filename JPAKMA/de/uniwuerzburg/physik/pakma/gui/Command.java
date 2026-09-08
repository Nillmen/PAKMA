package de.uniwuerzburg.physik.pakma.gui;

/**
 * Describe class <code>Command</code> here.
 *
 * @version $Revision: 1.3 $
 * @see CommandProcessor
 **/

public abstract class Command implements Cloneable {
    protected boolean done;
    private CommandProcessor processor;
    
    public CommandProcessor getCommandProcessor() {
        return processor;
    }

    public boolean isDone() {
        return done;
    }

    public boolean isRevertible() {
        return true;
    }

    public boolean execute( CommandProcessor processor ) {
        this.processor = processor;
        if ( isDone() )
             return false;
        else {
            doIt();
            return done = true;
        }
    }

    public boolean undo( CommandProcessor processor ) {
        this.processor = processor;
        if ( isDone() ) {
            undoIt();
            done = false;
            return true;
        } else
            return false;
    }

    /**
     * Erzeugt ein neues Exemplar der gleichen Klasse
     *
     * @return ein neues Command-Exemplar
     **/
    public Object clone() {
        try {
            return (Command)super.clone();
        } catch ( CloneNotSupportedException e ) {
            throw new InternalError();
        }
    }

    abstract public String getDescription();
    abstract protected void doIt();
    abstract protected void undoIt();
}
