package de.uniwuerzburg.physik.pakma.gui.control;


import java.awt.*;
import java.awt.event.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.widget.*;
import de.uniwuerzburg.physik.pakma.gui.command.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;


/**
 * ResizeWidgetStrategy
 *
 * @version $Revision: 1.12 $
 **/

public class PinWidgetControl extends WidgetDesignControl{
    private AnimWidgetBase activeWidget;
    private String targetPoint;
    private int hotSpot;
    private Point origin = new Point();
    private boolean isRigid;
    private Command savedPos;
    private Rectangle bounds;

    public int getHotSpot() {
        return hotSpot;
    }

    protected Command getMoveCmd( WidgetModifier mod, Rectangle rect ) {
        Command cmd;
        if ( rect==null )
            cmd = new PinWidgetMoveCommand( mod.getModel(), null );
        else
            cmd = new PinWidgetMoveCommand( mod.getModel(), new Point( rect.x, rect.y ) );
        if ( cmd instanceof TransformCoordinateCommandBase )
            ((TransformCoordinateCommandBase)cmd).setTrafo( false );
        return cmd;
    }

    public void mousePressed( MouseEvent e ) {
        super.mousePressed( e );
        if ( e.getSource() instanceof PinWidgetModifier ) {
            PinWidgetModifier pwm = (PinWidgetModifier) e.getSource();
            Point abspos = new Point( e.getX()+pwm.getX(), e.getY()+pwm.getY() );
            hotSpot = pwm.getHotSpot( (int) abspos.getX(), (int) abspos.getY() );
            boolean band = e.isShiftDown() || e.isMetaDown();
            if ( band || hotSpot==PinWidgetModifier.SPOT_DRAGLINE ) {
                pwm.setRubberPoint( abspos );
                pwm.setRubberActive( true );
                pwm.repaint();
            } else {
                if ( hotSpot==WidgetModifier.SPOT_NONE ) {
                    Widget w = pwm.getWidget();
                    ( w.getPanel() ).dispatchEvent( EventUtil.reroute( e, pwm, w.getPanel() ) );
                }
                isRigid = ( pwm.getModel().getInt( PinWidget.ATTR_RIGID_CONNECTION ) == 1 );
                origin = e.getPoint();
                if ( !isRigid ) {
                    Point p = new Point( pwm.getModel().getInt( WidgetModel.ATTR_X ),
                                         pwm.getModel().getInt( WidgetModel.ATTR_Y ) );
                    Rectangle fb = pwm.getFullBounds();
                    int dx = p.x - fb.x;
                    int dy = p.y - fb.y;
                    origin.x -= dx;
                    origin.y -= dy;
                }
            }
        } else
            hotSpot = WidgetModifier.SPOT_NONE;
    }

    public void mouseDragged( MouseEvent e ) {
        PinWidgetModifier wm = (PinWidgetModifier)e.getSource();
    	if ( wm.isRubberActive() )
            mouseDraggedMiddle( wm, e );
        else if ( (e.getModifiers() & MouseEvent.BUTTON1_MASK)!=0 )
            mouseDraggedLeft( wm, e );
    }

    /**
     * Pin bewegen:
     **/
    protected void mouseDraggedLeft( PinWidgetModifier pwm, MouseEvent e ) {
        if ( hotSpot != WidgetModifier.SPOT_NONE ) {
            if ( savedPos==null ) {
                savedPos = getMoveCmd( pwm, null );
                savedPos.execute( null );
            }
            Point p = new Point( pwm.getModel().getInt( WidgetModel.ATTR_X ),
                                 pwm.getModel().getInt( WidgetModel.ATTR_Y ) );
            int dx = 0;
            int dy = 0;
            if ( !isRigid ) {
                Rectangle fb = pwm.getFullBounds();
                dx = p.x - fb.x;
                dy = p.y - fb.y;
            }
            p.x = (int) ( p.getX() + e.getX() - dx - origin.getX() );
            p.y = (int) ( p.getY() + e.getY() - dy - origin.getY() );
            pwm.getPanel().getPlacement().convert( p );
            bounds = new Rectangle( p, pwm.getSize() );
            getMoveCmd( pwm, pwm.getChildBounds( bounds ) ).execute( null );
        }
    }

    /**
     * Connection erstellen:
     **/
    protected void mouseDraggedMiddle( PinWidgetModifier pwm, MouseEvent e ) {
        if ( hotSpot!=WidgetModifier.SPOT_NONE ) {
            Point abspos = new Point( e.getX()+pwm.getX(), e.getY()+pwm.getY() );
            pwm.setRubberPoint( abspos );
            pwm.repaint();
            //Nach Widgets suchen:
            Rectangle preservedBounds = new Rectangle( pwm.getBounds() );
            pwm.setBounds( 0, 0, 0, 0 );
            Component c = pwm.getPanel().getComponentAt( abspos );
            if ( (activeWidget != null) && ( (c == null) || !c.equals(activeWidget) ) ) {
                activeWidget.setTerminalsVisible(false);
                activeWidget.repaint();
                pwm.setTargeted( false );
            }
            if ( c instanceof AnimWidgetBase && !c.equals( pwm.getWidget() ) ) {
                activeWidget = (AnimWidgetBase) c;
                if ( !activeWidget.getTerminalsVisible() ) {
                    activeWidget.setTerminalsVisible(true);
                    activeWidget.repaint();
                }
                targetPoint = activeWidget.getTerminalName( abspos );
                pwm.setTargeted( targetPoint!=null
                                 && !activeWidget.getTerminalPoint( targetPoint ).equals( new Point(0,0) ) );
                //die zweite Bedingung ist ein bisschen pfui...
            }
            pwm.setBounds( preservedBounds );
        }
    }

    public void mouseReleased( MouseEvent e ) {
        if ( e.getSource() instanceof PinWidgetModifier ) {
            PinWidgetModifier pwm = (PinWidgetModifier) e.getSource();
            if ( pwm.getTargeted() ) {
                pwm.getView().execute( new PinWidgetSnapCommand( pwm.getModel(),
                                                                 activeWidget.getName(),
                                                                 targetPoint ) );
            } else if ( bounds!=null && savedPos!=null ) {
                savedPos.undo( null );
                pwm.getView().execute( getMoveCmd( pwm, bounds ) );
            }
            pwm.setTargeted( false );
            pwm.setRubberActive( false );
            pwm.setBounds( pwm.getFullBounds() );
            pwm.repaint();
            savedPos = null;
        }
    }
}
