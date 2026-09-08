package de.uniwuerzburg.physik.pakma.gui.command;


import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * PinWidgetClearCommand
 *
 * L�scht alle Verbindungen eines PinWidget
 *
 *
 * zuletzt bearbeitet von M. Suleder 25.06.2001
 * @version $Revision: 1.3 $
 * @see Command
 **/

public class PinWidgetClearCommand extends Command {
    private WidgetModel model;

    public PinWidgetClearCommand( WidgetModel model ) {
        this.model = model;
    }
    
    protected void doIt() {
    	//System.out.println("PinWidget: Alle Verbindungen l�schen...");
    	int num = 0;
    	if ( model.contains( PinWidget.ATTR_TARGET_COUNT ) )
            num = model.getInt( PinWidget.ATTR_TARGET_COUNT );
        model.beginTransaction();
        for ( int i=0; i<num; i++ ) {
        	model.remove( PinWidget.ATTR_TARGET_NAME + i );
        	model.remove( PinWidget.ATTR_TARGET_POINT + i );
        	}
        model.remove( PinWidget.ATTR_TARGET_COUNT );
        model.endTransaction();
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "clear all connections of the pinWidget";
    }
}


