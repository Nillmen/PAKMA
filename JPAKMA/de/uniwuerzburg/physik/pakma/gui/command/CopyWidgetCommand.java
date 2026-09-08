package de.uniwuerzburg.physik.pakma.gui.command;


import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>CopyWidgetCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class CopyWidgetCommand extends Command {
    protected View view;
    protected WidgetModel model;

    public CopyWidgetCommand( View view, WidgetModel model ) {
        this.view = view;
        this.model = model;
    }

    protected void doIt() {
        view.setAttribute( View.VIEW_ATTR_CLIPBOARD, model );
    }

    protected void undoIt() {
    }

    public String getDescription() {
        return "Copy widget";
    }
}

