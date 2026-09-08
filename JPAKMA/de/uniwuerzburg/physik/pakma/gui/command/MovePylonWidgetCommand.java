package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.Point;

import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * @version $Revision: 1.2 $
 * @see Command
 **/

public class MovePylonWidgetCommand extends MoveWidgetCommand {
    protected String key;

    public MovePylonWidgetCommand( WidgetModel model,
                                   String key, Point pos ) {
        super( model, pos );
        this.key = key;
    }

    protected void doIt() {
        Object obj = model.get( key );
        Point oldPos;
        oldPos = (obj instanceof Point)?new Point( (Point)obj ):null;
        if ( pos!=null )
            model.put( key, pos ); 
        pos = oldPos;
    }

    protected void undoIt() {
        doIt();
    }
}


