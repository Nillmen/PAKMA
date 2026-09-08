//
//  Oscilloscope.java
//
//  Created by Stefan Schoenberger on Thu Feb 27 2003.
//  Copyright (c) 2003 Stefan Schoenberger <sschoen@sigma.de>.
//  All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.util;

import java.awt.*;
import java.awt.image.*;
import java.awt.event.*;
import javax.swing.*;

public class Oscilloscope extends JPanel implements TimingListener {
    private Image scope = null;
    private Image scopeBg = null;
    private ScopeTimer timer = null;
    private MouseControl mouseControl = null;
    private final static int BEAM_SIZE = 2;
    private final static int SCALA_STEP = 20;
    private final static int TRACE = 5;
    private final static Color[] traceColors = {
        new Color( 196, 255, 196 ),
        new Color( 128, 216, 128 ),
        new Color( 64, 196, 64 ),
        new Color( 32, 168, 32 ),
        new Color( 32, 128, 32 )
    };
    private final static Color bgColor = new Color( 32, 64, 32 );
    private final static Color scalaColor = new Color( 96, 96, 96 );
    private OscilloscopeDataSource source = null;
    private int traceBuf[] = new int[TRACE];
    private double zeroOffset = 0.0;
    private double scaleFactor = 1.0;
    private double range = 20.0;
    private int timebase = 20;
    private int yZero = 0;
    private int xBeam = 0;
    private int scopeWidth = 0;
    private int scopeHeight = 0; 
    
    public Oscilloscope( OscilloscopeDataSource source, int ms ) {
        this.source = source;
        timebase = ms;
        addMouseListener( mouseControl = new MouseControl() );
    }

    public void setTimebase( int ms ) {
        timebase = ms;
        if ( timer==null ) {
            timer = new ScopeTimer( ms, this );
            timer.start();
        } else
            timer.setTiming( ms );
    }

    public int getTimebase() {
        return timebase;
    }

    public synchronized void stop() {
        if ( timer!=null ) {
            timer.halt();
            timer = null;
        }
    }

    public synchronized void start() {
        if ( timer==null )
            setTimebase( timebase );
    }

    protected boolean isRunning() {
        return timer!=null;
    }
    
    public void setRange( double range ) {
        this.range = range;
        try {
            scaleFactor = scopeHeight/range;
        } catch ( Exception e ) {
            scaleFactor = 1.0;
        }
    }
    
    protected void finalize() throws Throwable {
        removeMouseListener( mouseControl );
        if ( timer!=null ) {
            timer.halt();
            timer = null;
        }
    }

    protected void createOscilloscope() {
        int w = getWidth();
        int h = getHeight();
        if ( scope==null ) {
            scope = new BufferedImage( w, h, BufferedImage.TYPE_INT_RGB );
            scopeBg = new BufferedImage( w, h, BufferedImage.TYPE_INT_RGB );
            yZero = h/2;
            xBeam = 0;
            scopeWidth = w;
            scopeHeight = h;
            scaleFactor = h/range;
            for ( int i=0; i<TRACE; i++ )
                traceBuf[i] = 0;
        }
        Graphics g = scopeBg.getGraphics();
        g.setColor( bgColor );
        g.fillRect( 0, 0, w, h );
        g.setColor( scalaColor );
        g.fillRect( 0, yZero, scopeWidth, 1 );
        for ( int y=yZero+SCALA_STEP; y<scopeHeight; y+=SCALA_STEP ) {
            g.fillRect( 0, y, scopeWidth, 1 );
            g.fillRect( 0, yZero+yZero-y, scopeWidth, 1 );
        }
        for ( int x=0; x<scopeWidth; x+=SCALA_STEP )
            g.fillRect( x, 0, 1, scopeHeight );
        g = scope.getGraphics();
        g.drawImage( scopeBg, 0, 0, this );
    }

    public void setBounds( int x, int y, int width, int height ) {
        scope = null;
        super.setBounds( x, y, width, height );
    }

    public void paint( Graphics g ) {
        if ( scope==null )
            createOscilloscope();
        g.drawImage( scope, 0, 0, this );
    }

    public void timerStopped() {
        repaint();
    }

    public synchronized void timerEvent() {
        double data;
        if ( source!=null ) {
            try {
                data = source.getCurrentValueForOscilloscope( 0L );
            } catch ( Exception e ) {
                data = 0.0;
            }
        } else
            data = 0.0;
        data = (data-zeroOffset)*scaleFactor;
        
        xBeam++;
        if ( xBeam>=scopeWidth )
            xBeam = 0;
        for ( int i=TRACE-1; i>0; i-- ) {
            traceBuf[i] = traceBuf[i-1];
        }
        int y = scopeHeight-(yZero + (int)data);
        if ( y<0 )
            y = 0;
        else if ( y>=scopeHeight )
            y = scopeHeight-1;
        traceBuf[0] = y;

        if ( scope==null )
            return;

        Graphics g = scope.getGraphics();
        g.drawImage( scopeBg, xBeam, 0, xBeam+BEAM_SIZE, scopeHeight,
                     xBeam, 0, xBeam+BEAM_SIZE, scopeHeight, this );
        for ( int i=0; i<TRACE; i++ ) {
            int x = xBeam-i;
            if ( x<0 )
                x += scopeWidth;
            g.setColor( traceColors[i] );
            g.fillRect( x, traceBuf[i], BEAM_SIZE, BEAM_SIZE );
        }
        if ( xBeam>=TRACE )
            repaint( xBeam-TRACE, 0, xBeam, scopeHeight );
        else
            repaint();
    }

    protected class ScopeTimer extends Thread {
        private int ms;
        private boolean stopped = false;
        private TimingListener listener = null;

        public ScopeTimer( int ms, TimingListener listener ) {
            setTiming( ms );
            this.listener = listener;
        }

        public void setTiming( int ms ) {
            if ( ms<5 )
                this.ms = 5;
            else
                this.ms = ms;
        }

        public void halt() {
            stopped = true;
            interrupt();
        }
        
        public void run() {
            while ( !stopped ) {
                if ( listener!=null )
                    listener.timerEvent();
                try {
                    sleep( ms );
                } catch ( Exception e ) {
                }
            }
            if ( listener!=null )
                listener.timerStopped();
        }
    }

    protected class MouseControl extends MouseAdapter {
        public void mousePressed( MouseEvent e ) {
            if ( isRunning() )
                stop();
            else
                start();
        }
    }
}

interface TimingListener {
    public void timerEvent();
    public void timerStopped();
}
