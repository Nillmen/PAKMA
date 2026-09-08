//
//  MouseDev.java
//  jpakma
//
//  Created by Stefan Sch�nberger on Fri Jul 25 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;


import java.awt.AWTException;
import java.awt.Component;
import java.awt.Cursor;
import java.awt.Point;
import java.awt.Robot;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.awt.event.MouseMotionListener;
import java.util.Vector;

import javax.swing.JComponent;
import javax.swing.SwingUtilities;
import javax.swing.Timer;

import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;


public class MouseDev {
    private final static boolean DEBUG = false;
    public final static int TIMEBASE_MIN = 25;
    public final static int TIMEBASE_DEFAULT = 50;
    private static MouseDev dev = null;
    private int timerDelay = TIMEBASE_DEFAULT; /* ms */
    private Vector listeners = null;
    private Cursor emptyCursor = null;
    private Timer timer = null;
    private int[] pos = new int[4];
    private Robot robot = null;
    private MouseMeasureController mmc;
    private boolean running = false;
    private JComponent component = null;

    protected MouseDev( JComponent comp ) {
        emptyCursor = Application.createEmptyCursor();
        setComponent( comp );
    }

    public static MouseDev getInstance( JComponent comp ) {
        if ( dev==null ) {
            dev = new MouseDev( comp );
            dev.initialize();
        }
        dev.setComponent( comp );
        return dev;
    }

    protected void setComponent( JComponent comp ) {
        component = comp;
    }

    /**
     * Hinzuf�gen eines LabProEventListener, der immer dann aufgerufen
     * wird, wenn Daten vom LabPro-Ger�t angekommen sind.
     **/
    public void addListener( MouseDevEventListener li ) {
        if ( listeners==null )
            listeners = new Vector();
        listeners.add( li );
    }

    /**
     * Entfernen eines LabProEventListener
     **/
    public void removeListener( MouseDevEventListener li ) {
        if ( listeners==null )
            return;
        listeners.remove( li );
        if ( listeners.size()==0 )
            listeners = null;
    }

    protected void fireMouseEvent( MouseDevEvent ev ) {
        if ( listeners==null )
            return;
        if ( DEBUG ) System.out.println( "Mouse.fireMouseEvent: "+ev );
        Object[] ls = listeners.toArray();
        for ( int i=0; i<ls.length; i++ ) {
            MouseDevEventListener l = (MouseDevEventListener)ls[i];
            l.incommingData( ev );
        }
    }
    
    private Robot getRobot() {
        return robot;
    }
    
    protected boolean initialize() {
        boolean ready = false;
        mmc = new MouseMeasureController();
        try {
            robot = new Robot();
            ready = true;
        } catch ( AWTException e ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "No mouse measurement possible!" );
        } catch ( Exception e1 ) {
            EventLog.out.put( EventLog.ERROR, this,
                              "Access to mouse denied" );
        }
        return ready;
    }

    public synchronized void startMeasurement( int delay ) {
        if ( running )
            return;
        running = true;

        Component glassPane = getGlassPane();
        if ( glassPane==null )
            return;
        glassPane.addMouseListener( mmc );
        glassPane.addMouseMotionListener( mmc );
        glassPane.setVisible( true );
        glassPane.setCursor( emptyCursor );

        pos[0] = pos[1] = pos[2] = pos[3] = 0;
        if ( timer!=null && timer.isRunning() )
            timer.stop();
        timer = null;
        if ( delay==0 ) {
            timerDelay = Math.max( delay, TIMEBASE_MIN );
            timer = new Timer( timerDelay,
                                           new TimerTickListener() );
            timer.start();
        }

        if ( DEBUG ) System.out.println( "MouseDev.startMeasurement()" );
    }

    public synchronized void stopMeasurement() {
        if ( !running )
            return;
        running = false;

        if ( timer!=null && timer.isRunning() )
            timer.stop();
        timer = null;

        Component glassPane = getGlassPane();
        if ( glassPane!=null ) {
            glassPane.setVisible( false );
            glassPane.removeMouseListener( mmc );
            glassPane.removeMouseMotionListener( mmc );
            glassPane.setCursor( null );
        }
        
        if ( DEBUG ) System.out.println( "MouseDev.stopMeasurement()" );
    }

    public void triggerMeasurement() {
        MouseDevEvent ev = null;
        synchronized( pos ) {
            pos[2] += pos[0];
            pos[3] += pos[1];
            long time = System.currentTimeMillis();
            ev = new MouseDevEvent( pos[0], pos[1], pos[2], pos[3], time );
            pos[0] = pos[1] = 0;
        }
        fireMouseEvent( ev );
    }

    // ---- swing ----

    protected Component getGlassPane() {
        if ( component!=null )
            return component.getRootPane().getGlassPane();
        else
            return null;
    }
    
    private Point getCenterOnScreen() {
        Point pt = getCenter();
        SwingUtilities.convertPointToScreen( pt, getGlassPane() );
        return pt;
    }

    private Point getCenter() {
        Component c = getGlassPane();
        return new Point( (int)(c.getWidth()/2), (int)(c.getHeight()/2) );
    }
    
    // ---- inner classes ----

    class MouseMeasureController extends MouseAdapter
        implements MouseMotionListener {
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
    }

    class TimerTickListener implements ActionListener {
        public void actionPerformed( ActionEvent e ) {
            triggerMeasurement();
        }
    }
}
