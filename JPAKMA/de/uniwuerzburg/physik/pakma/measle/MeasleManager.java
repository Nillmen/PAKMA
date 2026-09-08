//
//  MeasleManager.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon Mar 10 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.util.*;
import de.uniwuerzburg.physik.pakma.measle.dev.*;
import de.uniwuerzburg.physik.pakma.model.*;

/**
 * MeasleManager
 *
 **/

public class MeasleManager implements MeasleManagerInterface {
    private final static boolean DEBUG = false;
    private Document doc = null;
    private LabProListener labProListener = null;
    private LabProLoader labProLoader = null;
    private boolean labProRealTime = false;
    private MouseDev mouseDev = null;
    private boolean mouseDevNoTimer = true;

    public MeasleManager( Document doc ) {
        this.doc = doc;
    }
    
    protected Document getDocument() {
        return doc;
    }

    protected WidgetModel getLabProModel() {
        if ( doc==null )
            return null;
        return (WidgetModel)doc.get( LabProLoader.MODEL_LABPRO );
    }        
    
    protected LabProDev setupLabPro() {
        WidgetModel model = getLabProModel();
        if ( model==null )
            return null;

        String port = model.getString( "port", null );
        if ( port==null )
            return null;
        if ( labProLoader==null )
            labProLoader = LabProLoader.getInstance();
        LabProDev lp = null;
        try {
            if ( "auto".equals( port ) )
                lp = labProLoader.open( null );
            else
                lp = labProLoader.open( port );
            if ( lp!=null ) {
                labProListener = new LabProListener();
                lp.addListener( labProListener );
                resetLabPro( lp );
            }
        } catch ( Exception ex ) {
            ex.printStackTrace();
            lp = null;
        }

        return lp;
    }

    protected void tidyupLabPro( LabProDev lp ) {
        lp.reset();
        if ( labProListener!=null ) {
            lp.removeListener( labProListener );
            labProListener = null;
        }
        if ( labProLoader!=null )
            labProLoader.close();
    }
    
    protected void resetLabPro( LabProDev lp ) {
        lp.reset();

        WidgetModel model = getLabProModel();
        if ( model==null )
            return;
        
        for ( int i=0; i<6; i++ ) {
            int chan = model.getInt( LabProLoader.getChannelKey( i ), 0 );
            int mode = model.getInt( LabProLoader.getModeKey( i ), 0 );
            if ( chan>0 )
                lp.activateChannel( chan, mode );
        }
    }

    protected void startLabPro( LabProDev lp, long timestep ) {
        if ( DEBUG )
            System.out.println( "MeasleManager.startLabPro: dt="+timestep );
        labProRealTime = true;
        lp.startRealtimeMeasurement( timestep );
    }
    
    protected void startLabPro( LabProDev lp, long timestep, int samples ) {
        if ( DEBUG )
            System.out.println( "MeasleManager.startLabPro: dt="+timestep+" N="+samples );
        labProRealTime = false;
        lp.startMeasurement( timestep, samples );
    }

    protected void stopLabPro( LabProDev lp ) {
        lp.reset();
    }

    protected Vector getChannelNamesLabPro( LabProDev lp ) {
        WidgetModel model = getLabProModel();
        if ( model==null )
            return null;

        String port = model.getString( "port", null );
        if ( port==null )
            return null;

        Vector v = new Vector();
        for ( int ch=0; ch<6; ch++ ) {
            int mode = model.getInt( LabProLoader.getModeKey( ch ), 0 );
            if ( mode!=0 )
                v.add( "LabPro:Channel#"+(ch+1) );
        }
        v.add( "LabPro:time" );
        return v;
    }

    protected void finalize() throws Throwable {
        tidyupMeasurement();
    }
    
    // ---------------------------------------------------------------------
    
    private LabProDev labPro = null;
    private Vector labProChannels = null;
    private int timeout = 1000;
    private int newTimeout = -1;
    private double[] data = null;
    private int[] redir = null;
    private String[][] sampledData = null;
    private int sampledSet = 0;

    public void setupMeasurement() {
        if ( labPro==null )
            labPro = setupLabPro();
        if ( mouseDev==null ) {
            mouseDev = MouseDev.getInstance( null ); // hier JComp. einsetzen!
            mouseDev.addListener( new MouseListener() );
        }
    }

    public void tidyupMeasurement() {
        if ( labPro!=null ) {
            tidyupLabPro( labPro );
            labPro = null;
        }
        if ( mouseDev!=null ) {
            mouseDev.stopMeasurement();
            mouseDev = null;
        }
    }
    
    public Vector getChannelNames() {
        if ( labPro==null )
            setupMeasurement();
        Vector names = new Vector();
        names.add( "<off>" );
        if ( labPro!=null ) {
            labProChannels = getChannelNamesLabPro( labPro );
            if ( labProChannels!=null ) {
                for ( int i=0; i<labProChannels.size(); i++ )
                    names.add( labProChannels.get( i ) );
            }
        } else
            labProChannels = null;
        return names;
    }

    public Vector getAllChannelNames() {
        Vector v = new Vector();
        for ( int ch=0; ch<6; ch++ ) {
            v.add( "LabPro:Channel#"+(ch+1) );
        }
        v.add( "LabPro:time" );
        return v;
    }
    
    public synchronized boolean defineMeasurement( Vector channels ) {
        if ( labProChannels==null ) {
            getChannelNames();
            if ( labProChannels==null )
                return false;
        }
        int count = channels.size();
        data = new double[count];
        redir = new int[count];
        for ( int i=0; i<count; i++ ) {
            String ch = channels.get( i ).toString();
            redir[i] = -1;
            data[i] = 0.0;
            for ( int j=0; j<labProChannels.size(); j++ ) {
                String s = labProChannels.get( j ).toString();
                if ( s!=null && s.equalsIgnoreCase( ch ) )
                    redir[i] = j;
            }
        }
        return true;
    }

    public boolean defineTrigger( String channel, int mode ) {
        return false;
    }

    /**
     * Startet eine Speichermessung - d.h. die Messwerte werden im internen
     * Speicher des Me�ger�tes abgelegt und erst nach Ende der Messung an
     * den Computer �bermitteln - mit einer Zeit von <code>ms</code>
     * Millisekunden zwischen zwei Messungen und insgesamt
     * <code>samples</code> Messungen.
     **/
    public boolean startMeasurement( double ms, int samples ) {
        if ( labPro==null )
            return false;

        if ( samples<=0 )
            return startMeasurement( ms );

        long timestep = Math.min( (long)(ms*1000.0), 16000000 );
        int channels = redir.length==0?1:redir.length;
        int maxsamples = 12*1024;
        if ( channels>0 && channels<=6 )
            maxsamples /= channels;
        samples = Math.min( maxsamples, samples );
        timeout = Math.max( samples*5+(int)(samples*(timestep/1e3))+5000, 5000 );
        newTimeout = -1;
        sampledData = null;
        labProListener.clear();
        startLabPro( labPro, timestep, samples );
        return true;
    }

    /**
     * Startet eine Echtzeitmessung - d.h. die Messwerte werden sofort
     * vom Me�ger�t an den Computer verschickt - mit einer Zeit von
     * <code>ms</code> Millisekunden zwischen zwei Messungen.
     **/
    public boolean startMeasurement( double ms ) {
        if ( labPro==null ) {
            if ( DEBUG )
                System.out.println( "MeasleManager.startMeasurement: no device" );
            return false;
        }

        long timestep = Math.min( (long)(ms*1000.0), 16000000 );
        int tsms = (int)(timestep/1000);
        if ( tsms>1000 )
            newTimeout = (tsms+tsms+tsms)/2+500;
        else
            newTimeout = tsms+500;
        if ( newTimeout<100 )
            newTimeout = 100;
        timeout = 5000;
        labProListener.clear();
        startLabPro( labPro, timestep );
        return true;
    }

    public boolean stopMeasurement() {
        if ( labPro!=null )
            stopLabPro( labPro );
        return true;
    }

    public double[] getMeasurement() {
        if ( labPro!=null ) {
            Answer a = null;
            if ( labProRealTime ) {
                a = labProListener.getAnswer();
            } else {
                if ( sampledData==null ) {
                    sampledData = new String[redir.length+1][];
                    for ( int i=0; i<sampledData.length; i++ ) {
                        labPro.sendDataRequest();
                        Answer an = labProListener.getAnswer();
                        if ( an!=null ) {
                            sampledData[i] = labPro.decomposeLongAnswer( an.getData() );
                        } else {
                            sampledData[i] = new String[0];
                            System.out.println( "getMeasurement: no data" );
                        }
                    }
                    sampledSet = 0;
                }
                if ( sampledData!=null ) {
                    StringBuffer s = new StringBuffer();
                    boolean eod = false;
                    s.append( "{ " );
                    for ( int i=0; i<sampledData.length; i++ ) {
                        if ( i>0 )
                            s.append( ", " );
                        try {
                            s.append( sampledData[i][sampledSet] );
                        } catch ( Exception e ) {
                            s.append( "0.0" );
                            eod = true;
                        }
                    }
                    s.append( " }" );
                    a = new Answer( s.toString() );
                    sampledSet = eod?0:sampledSet+1;
                }
            }
            if ( a!=null ) {
                String s[] = labPro.decomposeAnswer( a.getData() );
                int count = s.length>redir.length?redir.length:s.length;
                for ( int i=0; i<count; i++ ) {
                    int r = redir[i];
                    if ( r<0 )
                        data[i] = 0.0;
                    else {
                        try {
                            data[i] = Double.parseDouble( s[r] );
                        } catch ( Exception de ) {
                            data[i] = 0.0;
                        }
                    }
                }
            } else
                System.out.println( "getMeasurement: NULL" );
        }
        return data;
    }

    // ---------------------------------------------------------------------

    protected class LabProListener implements LabProEventListener {
        private LinkedList answers = null;

        public LabProListener() {
            answers = new LinkedList();
        }

        public synchronized Answer getAnswer() {
            if ( answers.isEmpty() ) {
                try {
                    wait( timeout );
                } catch ( InterruptedException e ) {
                }
            }
            Answer answer;
            if ( answers.isEmpty() )
                answer = null;
            else
                answer = (Answer)answers.removeFirst();
            notifyAll();
            return answer;
        }

        public synchronized void incommingData( Answer answer ) {
            if ( mouseDevNoTimer )
                mouseDev.triggerMeasurement();
            if ( newTimeout>0 ) {
                timeout = newTimeout;
                newTimeout = -1;
            }
            answers.addLast( answer );
            notifyAll();
        }

        public synchronized void clear() {
            answers.clear();
        }
    }

    protected class MouseListener implements MouseDevEventListener {
        public void incommingData( MouseDevEvent event ) {
            // Event abspeichern
        }
    }
}
