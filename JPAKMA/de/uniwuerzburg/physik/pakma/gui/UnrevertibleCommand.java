/**
 * <code>Command</code> das kein Undo kennt.
 *
 * @see Command
 **/

package de.uniwuerzburg.physik.pakma.gui;


public abstract class UnrevertibleCommand extends Command {
    public boolean isRevertible() {
        return false;
    }

    protected void undoIt() { }
}
