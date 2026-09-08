package de.uniwuerzburg.physik.pakma.gui.widget;

import java.awt.AWTException;
import java.awt.Color;
import java.awt.Component;
import java.awt.Cursor;
import java.awt.Dimension;
import java.awt.Graphics;
import java.awt.Point;
import java.awt.Robot;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.KeyEvent;
import java.awt.event.KeyListener;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.event.MouseMotionListener;
import java.util.Observable;

import javax.swing.Icon;
import javax.swing.JLabel;
import javax.swing.SwingUtilities;
import javax.swing.Timer;

import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.pme.script.*;

/**
 * MouseMeasureWidget
 *
 **/
public class MouseMeasureWidget
    extends InteractiveWidgetBase implements PASCLEventListener {
    public final static String ATTR_ACTIVE = "active";
    public final static String ATTR_DELAY = "delay";
    public final static int DEFAULT_TIMER_DELAY = 50;
    public final static Icon DEFAULT_ICON
        = new ResourceIcon( "images/mouse.gif" );
    public final static Icon ANIMATED_ICON
        = new ResourceIcon( "images/mouse_measure.gif" );
    public final static Icon EMPTY_ICON = null;

    protected Timer timer = null;
    protected Cursor emptyCursor;
    protected int[] pos = new int[4];
    protected Dimension iconSize = null;
    protected Robot robot = null;
    protected JLabel label = null;
    protected int timerDelay = DEFAULT_TIMER_DELAY;
    protected MouseMeasureController mmc;
    protected int timerTick = 0;
    private boolean running = false;
    private boolean active = false;

    public MouseMeasureWidget() {
        super();
        emptyCursor = Application.createEmptyCursor();
        mmc = new MouseMeasureController();
        try {
            robot = new Robot();
        } catch ( AWTException e ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "No mouse measurement possible!" );
        } catch ( Exception e1 ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Access to mouse denied" );
        }
        try {
            iconSize = new Dimension( DEFAULT_ICON.getIconWidth(),
                                      DEFAULT_ICON.getIconHeight() );
        } catch ( Exception e2 ) {
            iconSize = new Dimension( 24, 24 );
        }
        add( setInteractiveComponent( label = new JLabel( DEFAULT_ICON ) ) );
    }

    public MouseMeasureWidget( WidgetModel model ) {
        super( model );
    }

    public boolean isResizeable() {
        return false;
    }

    public WidgetModifier getMoveModifier() {
        return new PMWidgetModifier( this );
    }

    public WidgetModifier getResizeModifier() {
        return getMoveModifier();
    }

    protected synchronized void startMeasurement() {
        if ( running )
            return;
        running = true;

        PASCLInterpreter pi = getInterpreter();
        if ( pi!=null )
            pi.addEventListener( this );

        Component glassPane = getGlassPane();
        if ( glassPane==null )
            return;
        glassPane.addMouseListener( mmc );
        glassPane.addMouseMotionListener( mmc );
        glassPane.addKeyListener( mmc );
        glassPane.setVisible( true );
        timerTick = 0;
        pos[0] = pos[1] = pos[2] = pos[3] = 0;
        if ( timer==null )
            timer = new Timer( timerDelay,
                                           new TimerTickListener() );
        timer.start();
        glassPane.setCursor( emptyCursor );
        label.setIcon( ANIMATED_ICON );
        System.out.println( "START" );
    }

    protected synchronized void stopMeasurement() {
        if ( !running )
            return;
        running = false;

        PASCLInterpreter pi = getInterpreter();
        if ( pi!=null )
            pi.removeEventListener( this );

        Component glassPane = getGlassPane();
        if ( glassPane==null )
            return;
        if ( timer!=null && timer.isRunning() )
            timer.stop();
        timer = null;
        glassPane.setVisible( false );
        glassPane.removeMouseListener( mmc );
        glassPane.removeMouseMotionListener( mmc );
        glassPane.removeKeyListener( mmc );
        label.setIcon( EMPTY_ICON );
        glassPane.setCursor( null );
        System.out.println( "STOP" );
    }

    protected Component getGlassPane() {
        WidgetPanel p = getPanel();
        if ( p!=null )
            return p.getRootPane().getGlassPane();
        else
            return null;
    }

    protected PASCLInterpreter getInterpreter() {
        try {
            WidgetPanel p = getPanel();
            View v = p.getView();
            return (PASCLInterpreter)v.getAttribute( "interpreter" );
        } catch ( Exception e ) {
            return null;
        }
    }

    protected void emergencyStop() {
        // Notbremse ziehen
        if ( running ) {
            getModel().setBoolean( ATTR_ACTIVE, false );
            stopMeasurement();
        }
    }

    public void setDesignMode( boolean design ) {
        super.setDesignMode( design );
        if ( design )
            emergencyStop();
        label.setIcon( design?DEFAULT_ICON:EMPTY_ICON );
    }

    public Dimension getPreferredSize( int size ) {
        return iconSize;
    }

    public void initializeModel( WidgetModel wm, Point pos, Dimension size ) {
        super.initializeModel( wm, pos, size );
        wm.setBoolean( ATTR_ACTIVE, false );
    }

    public ActionStrategy getChangeColorAction() {
        return new DialogColorAction( model );
    }

    public Color getPreferredColor() {
        return new Color( 0, 0, 0, 0 );
    }

    public void paintComponent( Graphics g ) {
        super.paintComponent( g );
        g.setColor( color );
        g.fillRect( 0, 0, getWidth() - 1, getHeight() - 1 );
    }

    protected void update( Observable o ) {
        super.update( o );

        int timerDelay = model.getInt( ATTR_DELAY, DEFAULT_TIMER_DELAY );
        if ( timerDelay<1 )
            timerDelay = DEFAULT_TIMER_DELAY;

        boolean act = model.getBoolean( ATTR_ACTIVE );
        if ( act!=active && robot!=null ) {
            active = act;
            if ( active )
                startMeasurement();
            else
                stopMeasurement();
        }
    }

    /**
     * Gibt die seit Start der Messung verstrichene Zeit in Timer-Ticks
     * zur�ck; die reale Zeit ergibt sich damit aus Timer-Ticks * Timer-Delay.
     **/
    public int getValue() {
        return timerTick;
    }

    /**
     * Gibt die von der Maus seit dem letzten Timerimpuls
     * zur�ckgelegte Strecke zur�ck.
     **/
    public int getValue( int i ) {
        if ( i>=0 && i<pos.length )
            return pos[i];
        else
            return 0;
    }

    /**
     * Mittelpunkt des Widgets in Bildschirm-Absolutkoordinaten
     **/
    private Point getCenterOnScreen() {
        Point pt = getCenter();
        SwingUtilities.convertPointToScreen( pt, getGlassPane() );
        return pt;
    }

    private Point getCenter() {
        Component c = getGlassPane();
        return new Point( (int)(c.getWidth()/2), (int)(c.getHeight()/2) );
    }

    private Robot getRobot() {
        return robot;
    }

    public String getSetupScript( WidgetModel wm ) {
        String script = new String();
        script += "<"+wm.getName()+">.";
        script += "setAttr";
        script += "(\""+ATTR_ACTIVE+"\",1);";
        return script;
    }

    public String getTidyupScript( WidgetModel wm ) {
        String script = new String();
        script += "<"+wm.getName()+">.";
        script += "setAttr";
        script += "(\""+ATTR_ACTIVE+"\",0);";
        return script;
    }

    // ---- PASCLEventListener ----

    public void runtimeExecEvent( PASCLEvent event ) {
        if ( event.getID()==PASCLEvent.RUNTIME_STOP_EVENT )
            emergencyStop();
    }
    public void runtimePrintEvent( PASCLEvent event ) {}
    public void runtimeEvent( PASCLEvent event ) {}
    public void compileEvent( PASCLEvent event ) {}

    // ---- inner classes ----

    class MouseMeasureController extends MouseAdapter
        implements MouseMotionListener, KeyListener {
        public void mouseMoved( MouseEvent e ) {
            mouseMotion( e );
        }

        public void mouseDragged( MouseEvent e ) {
            mouseMotion( e );
        }

        public void mouseMotion( MouseEvent e ) {
            if ( !running )
                return;
            Point center = getCenter();
            synchronized( pos ) {
                pos[0] += e.getPoint().x - center.x;
                pos[1] += e.getPoint().y - center.y;
            }
            //Maus auf Mitte zur�cksetzen:
            if ( getRobot()!=null ) {
                center = getCenterOnScreen();
                getRobot().mouseMove( center.x, center.y );
            }
        }

        public void mouseExited( MouseEvent e ) {
            mouseMotion( e );
        }

        public void mousePressed( MouseEvent e ) {
//             if ( (e.getButton() & MouseEvent.BUTTON2)!=0 )
            model.setBoolean( ATTR_ACTIVE, false );
        }

        public void keyPressed( KeyEvent e ) {
        }

        public void keyReleased( KeyEvent e ) {
        }

        public void keyTyped( KeyEvent e ) {
            System.out.println( "KEY" );
            model.setBoolean( ATTR_ACTIVE,
                              (e.getKeyCode()==KeyEvent.VK_ESCAPE) );
        }
    }

    class TimerTickListener implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            synchronized( pos ) {
                pos[2] += pos[0];
                pos[3] += pos[1];
                model.beginTransaction();
                model.setInt( ATTR_VALUE, ++timerTick );
                model.setInt( ATTR_VALUE+0, pos[0] );
                model.setInt( ATTR_VALUE+1, pos[1] );
                model.setInt( ATTR_VALUE+2, pos[2] );
                model.setInt( ATTR_VALUE+3, pos[3] );
                model.endTransaction();
                pos[0] = pos[1] = 0;
            }
        }
    }
}

