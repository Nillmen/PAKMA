package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>CutWidgetCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see Command
 * @see DeleteWidgetCommand
 **/

public class CutWidgetCommand extends DeleteWidgetCommand {
    protected View view;

    public CutWidgetCommand( View view, WidgetModel model ) {
        super( model );
        this.view = view;
    }

    protected void doIt() {
        super.doIt();
        view.setAttribute( View.VIEW_ATTR_CLIPBOARD, model );
    }

    protected void undoIt() {
        super.undoIt();
    }

    public String getDescription() {
        return "Cut widget";
    }
}
