package de.uniwuerzburg.physik.pakma.gui.control;

import java.awt.event.MouseEvent;
import java.awt.geom.Point2D;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;


/**
 * RotatePolygonControl
 *
 * @version $Revision: 1.14 $
 **/

public class RotatePolygonControl extends RotateControlBase {
    private Command savedAngle;
    private Command savedPoint;
    private Double phi;
    private Point2D rot;

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( e.getSource() instanceof RotateModifier ) {
            RotateModifier rm = (RotateModifier) e.getSource();
            //*Widget drehen (Kn�del bewegen):
            if ( getHotSpot()==RotateModifier.SPOT_HAND && savedAngle==null ) {
                savedAngle = new RotateTransformWidgetCommand( rm.getModel(), null );
                savedAngle.execute( null );
            }
            //*Drehzentrum bewegen:
            if ( getHotSpot()==RotateModifier.SPOT_CENTER && savedPoint==null ) {
                savedPoint = new SetRotatePointCommand( rm.getModel(), null );
                savedPoint.execute( null );
            }
        }
    }

    public void mouseDragged( MouseEvent e ) {
        if ( e.getSource() instanceof RotateModifier ) {
            RotateModifier rm = (RotateModifier) e.getSource();
            //*Widget drehen (Kn�del bewegen):
            if ( getHotSpot()==RotateModifier.SPOT_HAND ) {
                rm.rotateTo( (int) e.getX(), (int) e.getY() );
                phi = new Double( rm.getAngle() );
                Command cmd = new RotateTransformWidgetCommand( rm.getModel(), phi );
                cmd.execute( null );
            }
            //*Drehzentrum bewegen:
            if ( getHotSpot()==RotateModifier.SPOT_CENTER ) {
            	rot = new Point2D.Double( e.getX(), e.getY() );
            	Command cmd = new SetRotatePointCommand( rm.getModel(), rot );
            	cmd.execute(null);
            }
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( getOrigin()==null )
            return;
        if ( e.getSource() instanceof RotateModifier ) {
            RotateModifier rm = (RotateModifier) e.getSource();
            //*Widget drehen (Kn�del bewegen):
            if ( getHotSpot() == RotateModifier.SPOT_HAND ) {
                if ( savedAngle!=null )
                    savedAngle.undo( null );
                if ( phi!=null )
                    rm.getView().execute( new RotateTransformWidgetCommand( rm.getModel(), phi ) );
            }
            //*Drehzentrum bewegen:
            if ( getHotSpot()==RotateModifier.SPOT_CENTER ) {
                if ( savedPoint!=null )
                    savedPoint.undo( null );
                if ( rot!=null )
                    rm.getView().execute( new SetRotatePointCommand( rm.getModel(), rot ) );
            }
            savedAngle = null;
            savedPoint = null;
        }
    }
}
