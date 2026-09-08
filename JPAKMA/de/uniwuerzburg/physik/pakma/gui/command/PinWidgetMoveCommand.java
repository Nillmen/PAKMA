package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;


/**
 *
 * PinWidgetMoveCommand
 *
 * @version $Revision: 1.12 $
 * @see Command
 **/

public class PinWidgetMoveCommand extends TransformCoordinateCommandBase {
    private Point2D position;

    public PinWidgetMoveCommand( WidgetModel model, Point2D position ) {
        super( model );
        this.position = position;
    }
    
    protected void doIt() {
    	if ( hasTrafo() ) {
    		position = getTrafo().transformToScreen( position );
    		}
    	Point2D oldPosition = new Point2D.Double();
    	oldPosition.setLocation( model.getDouble( WidgetModel.ATTR_X ), model.getDouble( WidgetModel.ATTR_Y ) );
    	if ( model!=null && position!=null ) {
        	double dx = position.getX() - oldPosition.getX();
        	double dy = position.getY() - oldPosition.getY();
        	model.beginTransaction();
        	model.setDouble( WidgetModel.ATTR_X, position.getX() ); 
        	model.setDouble( WidgetModel.ATTR_Y, position.getY() );
        	model.endTransaction();
        	//Verkn�pfte Objekte verschieben:
        	boolean isRigid = ( model.getInt( PinWidget.ATTR_RIGID_CONNECTION ) == 1 );
        	if ( !isRigid ) return;
        	WidgetModel targetModel;
		String targetKey;
		for ( int i=0; i<model.getInt( PinWidget.ATTR_TARGET_COUNT ); i++ ) {
			targetKey  = model.getString( PinWidget.ATTR_TARGET_POINT + i );
			targetModel = (WidgetModel) model.getDocument().get( model.getString( PinWidget.ATTR_TARGET_NAME + i ) );
			if ( targetModel==null ) continue;
			Widget w = WidgetFactory.getPrototype( targetModel );
			if ( w instanceof ArrowWidget ) {
				Point2D pt = targetModel.getPoint( targetKey );
				pt.setLocation( pt.getX() + dx, pt.getY() + dy );
				targetModel.beginTransaction();
				targetModel.setPoint( targetKey, pt );
				targetModel.endTransaction();
			} else {
				Point2D pt = new Point2D.Double();
        			pt.setLocation( targetModel.getDouble( WidgetModel.ATTR_X )
        					+ targetModel.getDouble( WidgetModel.ATTR_WIDTH ) / 2 + dx,
        			                targetModel.getDouble( WidgetModel.ATTR_Y )
        			                + targetModel.getDouble( WidgetModel.ATTR_HEIGHT ) / 2 + dy );
        			Command cmd = new MoveWidgetCenterCommand( targetModel, pt.getX(), pt.getY() );
        			if ( cmd instanceof TransformCoordinateCommandBase )
            				( (TransformCoordinateCommandBase) cmd ).setTrafo( false );
    				if ( cmd != null ) cmd.execute( null );
				}
			}
		}
	position = oldPosition;
    }

    protected void undoIt() {
        doIt();
    }
    
    public String getDescription() {
        return "Move pin and associated widgets";
    }

}


