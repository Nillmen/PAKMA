package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 * Dieses Command verschiebt das Zentrum eines Widgets an
 * die angegebene Position und funktioniert fuer alle Widgets.
 *
 * @version $Revision: 1.8 $
 * @see Command
 **/

public class MoveWidgetCenterCommand extends TransformCoordinateCommandBase {
    private double posx;
    private double posy;

    public MoveWidgetCenterCommand( WidgetModel model, int posx, int posy ) {
    	super( model );
        this.posx = posx;
        this.posy = posy;
    }

    public MoveWidgetCenterCommand( WidgetModel model, double posx, double posy ) {
    	super( model );
        this.posx = posx;
        this.posy = posy;
    }

    protected void doIt() {
        Widget proto = WidgetFactory.getPrototype( model );
        if ( proto==null )
            return;
        if ( proto instanceof TransformWidgetBase ) {
            if ( hasTrafo() ) {
                Point2D pos = getTrafo().transformToScreen( posx, posy );
                posx = pos.getX();
                posy = pos.getY();
            }
            double w = model.getDouble( WidgetModel.ATTR_WIDTH );
            double h = model.getDouble( WidgetModel.ATTR_HEIGHT );
            posx -= w / 2;
            posy -= h / 2;
            Command cmd = proto.getMoveCommand( model, posx, posy );
            //nicht nochmal transformieren:
            if ( cmd instanceof TransformCoordinateCommandBase )
                ( (TransformCoordinateCommandBase) cmd ).setTrafo( false );
            if ( cmd!=null )
                cmd.execute( null );
        } else {
            double x = model.getInt( WidgetModel.ATTR_X );
            double y = model.getInt( WidgetModel.ATTR_Y );
            double w2 = model.getInt( WidgetModel.ATTR_WIDTH )*0.5;
            double h2 = model.getInt( WidgetModel.ATTR_HEIGHT )*0.5;
            double cx = posx-w2;
            double cy = posy-h2;
            posx = x+w2;
            posy = y+h2;
            Command cmd = proto.getMoveCommand( model, cx, cy );
            if ( cmd!=null )
                cmd.execute( null );            
        }
    }

    protected void undoIt() {
        doIt();
    }

    public String getDescription() {
        return "Move widget center";
    }
}


