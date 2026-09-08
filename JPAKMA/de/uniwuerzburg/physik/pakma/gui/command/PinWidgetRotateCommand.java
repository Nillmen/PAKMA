package de.uniwuerzburg.physik.pakma.gui.command;

import java.awt.geom.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 *
 * PinWidgetMoveCommand
 *
 * @version $Revision: 1.7 $
 * @see Command
 **/

public class PinWidgetRotateCommand extends Command {
    private WidgetModel model;
    private Double phi;

    public PinWidgetRotateCommand( WidgetModel model, Double phi ) {
        this.model = model;
        this.phi = new Double( phi.doubleValue() );
    }

    protected void doIt() {
        Double oldPhi = new Double( model.getDouble( WidgetModel.ATTR_ANGLE ) );
        if ( model!=null && phi!=null ) {

            model.beginTransaction();
            model.setDouble( WidgetModel.ATTR_ANGLE,
                             phi.doubleValue() % ( 2 * Math.PI ) );
            model.endTransaction();
            //Verkn�pfte Objekte verschieben:
            boolean isRigid = (model.getInt( PinWidget.ATTR_RIGID_CONNECTION )==1);
            if ( !isRigid )
                return;
            int targetCount = model.getInt( PinWidget.ATTR_TARGET_COUNT );
            Document doc = model.getDocument();
            String targetName;
            WidgetModel targetModel;
            String targetKey;
            Point2D center = new Point2D.Double();
            center.setLocation( model.getInt( WidgetModel.ATTR_X ),
                                model.getInt( WidgetModel.ATTR_Y ) );
            AffineTransform at = AffineTransform.getRotateInstance(
                                    oldPhi.doubleValue() - phi.doubleValue(),
                                    center.getX(), center.getY() );
            for ( int i=0; i<targetCount; i++ ) {
                targetKey = model.getString( PinWidget.ATTR_TARGET_POINT+i );
                targetName = model.getString( PinWidget.ATTR_TARGET_NAME+i );
                targetModel = (WidgetModel)doc.get( targetName );
                if ( targetModel==null )
                    continue;
                Widget w = WidgetFactory.getPrototype( targetModel );
                if ( w instanceof ArrowWidget ) {
                    Point2D target = targetModel.getPoint( targetKey );
                    at.transform( target, target );
                    targetModel.beginTransaction();
                    targetModel.setPoint( targetKey, target );
                    targetModel.endTransaction();
                } else if ( w instanceof PinWidget ) {
                    Point2D target = new Point2D.Double(
                               targetModel.getDouble( WidgetModel.ATTR_X ),
                               targetModel.getDouble( WidgetModel.ATTR_Y ) );
                    at.transform( target, target );
                    targetModel.beginTransaction();
                    targetModel.setDouble( WidgetModel.ATTR_X,
                                           target.getX() );
                    targetModel.setDouble( WidgetModel.ATTR_Y,
                                           target.getY() );
                    targetModel.endTransaction();
                } else if ( w instanceof TransformWidgetBase ) {
                    moveTransformWidget( targetModel, at );
                } else {
                    Point2D target = new Point2D.Double();
                    target.setLocation(
                       targetModel.getDouble( WidgetModel.ATTR_X )
                       + targetModel.getDouble( WidgetModel.ATTR_WIDTH )/2,
                       targetModel.getDouble( WidgetModel.ATTR_Y )
                       + targetModel.getDouble( WidgetModel.ATTR_HEIGHT )/2 );
                    at.transform( target, target );
                    Command cmd = new MoveWidgetCenterCommand( targetModel,
                                                               target.getX(),
                                                               target.getY() );
                    cmd.execute( null );
                }
            }
        }
        phi = oldPhi;
    }

    protected void undoIt() {
        doIt();
    }

    /**
     * Die herk�mmlichen Move-Commands (z.B. MoveWidgetCenterCommand) f�hren
     * zu starken Rundungsfehlern, weil sie auf die Integerwerte des
     * Boundingrechtecks zur�ckgreifen.  Dadurch wandert das Objekt nach
     * mehreren aufeinanderfolgenden Drehungen weg.  Das folgende "Command"
     * rechnet mit dem Mittelpunkt des zugrundeliegenden Path und somit mit
     * double precision.  Das ist exakter aber sicher auch langsamer.
     **/
    public void moveTransformWidget( WidgetModel targetModel,
                                     AffineTransform at ) {
        //Berechnung von target:
        TransformWidgetBase w = (TransformWidgetBase)WidgetFactory.getPrototype( targetModel );
        Rectangle2D rect = w.getExactBoundsFromModel( targetModel );
        Point2D target = new Point2D.Double( rect.getCenterX(),
                                             rect.getCenterY() );
        double dx = target.getX();
        double dy = target.getY();
        at.transform( target, target );
        dx = target.getX() - dx;
        dy = target.getY() - dy;
        //Move(-Command):
        Point2D pt;
        int num = targetModel.getInt( TransformWidgetBase.NUMBER_OF_POINTS );
        targetModel.beginTransaction();
        for ( int i=0; i<num; i++ ) {
            pt = targetModel.getPoint( "p0"+i );
            pt.setLocation( pt.getX() + dx, pt.getY() + dy );
            targetModel.setPoint( "p0" + i, pt );
        }
        pt = targetModel.getPoint( TransformWidgetBase.CENTER_OF_ROTATION );
        pt.setLocation( pt.getX() + dx, pt.getY() + dy );
        targetModel.setPoint( TransformWidgetBase.CENTER_OF_ROTATION, pt );
        targetModel.setInt( WidgetModel.ATTR_X, (int)( rect.getX() + dx ) );
        targetModel.setInt( WidgetModel.ATTR_Y, (int)( rect.getY() + dy ) );
        targetModel.endTransaction();
    }

    public String getDescription() {
        return "Rotate pin and associated widgets around pin";
    }
}
