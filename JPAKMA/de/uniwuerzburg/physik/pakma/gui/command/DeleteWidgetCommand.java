package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>DeleteWidgetCommand</code> here.
 *
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class DeleteWidgetCommand extends Command {
    protected Document doc;
    protected Model model;

    public DeleteWidgetCommand( WidgetModel model ) {
        this.model = model;
        this.doc = model.getDocument();
    }

    protected void doIt() {
        model = doc.remove( model );
    }

    protected void undoIt() {
        if ( model!=null ) {
            model.remove( WidgetModel.TEMP_PREFIX+"widget" );
            doc.put( model );
        }
    }

    public String getDescription() {
        return "Delete widget";
    }
}

