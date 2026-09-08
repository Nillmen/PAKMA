package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.Point;
import java.awt.geom.Point2D;

import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>MoveWidgetCommand</code> here.
 *
 * @version $Revision: 1.8 $
 * @see Command
 **/

public class MoveWidgetCommand extends TransformCoordinateCommandBase {
    protected Point pos;

    public MoveWidgetCommand( WidgetModel model, Point pos ) {
        super( model );
        this.pos = pos;
    }

    protected void doIt() {
        if ( hasTrafo() ) {
            Point2D pos2d = new Point2D.Double( pos.getX(), pos.getY() );
            pos2d = getTrafo().transformToScreen( pos2d );
            pos.setLocation( (int) pos2d.getX(), (int) pos2d.getY() );
        }
        Point oldPos = new Point();
        oldPos.x = model.getInt( WidgetModel.ATTR_X );
        oldPos.y = model.getInt( WidgetModel.ATTR_Y );
        if ( pos!=null ) {
            model.beginTransaction();
            model.setInt( WidgetModel.ATTR_X, pos.x ); 
            model.setInt( WidgetModel.ATTR_Y, pos.y );
            model.endTransaction();
        }
        pos = oldPos;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move widget";
    }
}
