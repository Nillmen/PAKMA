package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.*;
import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Describe class <code>ResizeWidgetCommand</code> here.
 *
 * @version $Revision: 1.5 $
 * @see Command
 **/

public class ResizeWidgetCommand extends Command {
    private Point2D pos;
    private Dimension2D size;
    private WidgetModel model;

    public ResizeWidgetCommand( WidgetModel model, Rectangle bounds ) {
        this.model = model;
        if ( bounds!=null ) {
            this.pos = bounds.getLocation();
            this.size = bounds.getSize();
        } else {
            this.pos = null;
            this.size = null;
        }
    }

    public ResizeWidgetCommand( WidgetModel model,
                                Point2D pos, Dimension2D size ) {
        this.model = model;
        this.pos = pos;
        this.size = size;
    }

    protected void doIt() {
        Point2D oldPos = new Point2D.Double( 
                               model.getInt( WidgetModel.ATTR_X ),
                               model.getInt( WidgetModel.ATTR_Y ) );
        Dimension2D oldSize = new Dimension(
                               model.getInt( WidgetModel.ATTR_WIDTH ),
                               model.getInt( WidgetModel.ATTR_HEIGHT ) );
        model.beginTransaction();
        if ( pos!=null ) {
            model.setInt( WidgetModel.ATTR_X, (int)pos.getX() ); 
            model.setInt( WidgetModel.ATTR_Y, (int)pos.getY() );
        }
        if ( size!=null ) {
            model.setInt( WidgetModel.ATTR_WIDTH, (int)size.getWidth() ); 
            model.setInt( WidgetModel.ATTR_HEIGHT, (int)size.getHeight() );
        }
        model.endTransaction();
        pos = oldPos;
        size = oldSize;
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Resize widget";
    }
}


