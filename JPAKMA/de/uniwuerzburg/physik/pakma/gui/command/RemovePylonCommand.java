package de.uniwuerzburg.physik.pakma.gui.command;

import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * @version $Revision: 1.2 $
 **/

public class RemovePylonCommand extends InsertPylonCommand {

    public RemovePylonCommand( WidgetModel model, String key ) {
        super( model, key, null );
    }

    protected void doIt() {
        super.undoIt();
    }

    protected void undoIt() {
        super.doIt();
    }

    public String getDescription() {
        return "Remove Pylon";
    }
}

