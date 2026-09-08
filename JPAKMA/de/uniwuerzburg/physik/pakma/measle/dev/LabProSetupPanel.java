//
//  LabProSetupPanel.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon Mar 03 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle.dev;

import java.awt.*;
import java.awt.event.*;
import java.util.*;
import javax.swing.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;

import de.uniwuerzburg.physik.pakma.measle.*;

public class LabProSetupPanel extends DevSetupPanel {
    private final static boolean DEBUG = false;
    private final static String PANEL_TITLE = "LabPro";
    private LabProChannelPanel channelPanel;
    private LabProPortPanel portPanel;
    private LabProLoader lp = null;
    private LabProDev lpDev = null;
    private Icon okIcon = new ResourceIcon( "images/dev_ok.gif" );
    private Icon errIcon = new ResourceIcon( "images/dev_error.gif" );
    private Document doc;
    private WidgetModel model;
    private double currentValue = 0.0;

    public LabProSetupPanel( MeasleControlCenter mcc ) {
        super( mcc );
        setDocument( mcc.getDocument() );
    }

    public void setup() {
        setLayout( new BorderLayout() );

        // Panels
        channelPanel = new LabProChannelPanel( model,
                                               Application.LT( "LabPro Channels" ),
                                               this );
        add( channelPanel, BorderLayout.CENTER );
        portPanel = new LabProPortPanel( model,
                                         Application.LT( "Connection" ),
                                         this );
        add( portPanel, BorderLayout.NORTH );
    }

    public String getTitle() {
        return PANEL_TITLE;
    }
    
    public void setDocument( Document doc ) {
        this.doc = doc;
        if ( doc!=null ) {
            model = (WidgetModel)doc.get( LabProLoader.MODEL_LABPRO );
            if ( model==null ) {
                model = new WidgetModel( this.doc, LabProLoader.MODEL_LABPRO );
                doc.put( model );
            }
        }
    }

    public void loadSettings() {
        channelPanel.loadSettings();
        portPanel.loadSettings();
    }

    public void saveSettings() {
        channelPanel.saveSettings();
        portPanel.saveSettings();
    }

    public void tidyup() {
        close();
    }
    
    public double getCurrentValueForOscilloscope( long time ) {
        return currentValue;
    }
    
    protected void close() {
        switchToPort( null );
    }
    
    // wird von Subpanel aufgerufen
    protected void switchToPort( String port ) {
        try {
            if ( lp!=null )
                lp.close();
        } catch ( Exception ex ) {
            lp = null;
            ex.printStackTrace();
        }
        if ( port!=null ) {
            lp = LabProLoader.getInstance();
            try {
                if ( "auto".equals( port ) )
                    port = null;
                lpDev = lp.open( port );
                if ( lpDev!=null ) {
                    // erfolgreich geoeffnet
                    portPanel.setStatus( okIcon,
                                         Application.LT( "Device found on " )
                                         +lp.getPortName() );
                    lpDev.addListener( new MeasurementListener() );
                    lpDev.reset();
                    // nur zum Test
                    //lpDev.activateChannel( 1, 2 );
                    //lpDev.startAutoMeasurement( 100 );
                } else {
                    portPanel.setStatus( errIcon,
                                         Application.LT( "No device found" ) );
                    currentValue = 0.0;
                }
            } catch ( Exception ex ) {
                ex.printStackTrace();
            }
        }
    }

    public boolean startSampleMode( int channel, int mode ) {
        if ( lpDev!=null ) {
            lpDev.reset();
            lpDev.activateChannel( channel, mode );
            if ( mode!=0 )
                lpDev.startRealtimeMeasurement( 100000 );
            if ( DEBUG )
                System.out.println( "Channel #"+channel+" to mode "+mode );
            return true;
        } else
            return false;
    }

    protected class TitledPanel extends JPanel {
        public TitledPanel( String title ) {
            if ( title!=null )
                setBorder( BorderFactory.createTitledBorder( title ) );
        }
    }

    protected class MeasurementListener implements LabProEventListener {
        public void incommingData( Answer answer ) {
            String[] a = lpDev.decomposeAnswer( answer );
            try {
                currentValue = Double.parseDouble( a[0] );
            } catch ( Exception e ) {
                currentValue = 0.0;
            }
            if ( DEBUG ) {
                for ( int i=0; i<a.length; i++ )
                    System.out.print( a[i]+" " );
                System.out.println( "" );
            }
        }
    }        
}

abstract class LabProPanel extends JPanel {
    protected WidgetModel model;

    public LabProPanel( WidgetModel model ) {
        this( model, null );
    }

    public LabProPanel( WidgetModel model, String title ) {
        this.model = model;
        if ( title!=null )
            setBorder( BorderFactory.createTitledBorder( title ) );
    }

    abstract public void loadSettings();
    abstract public void saveSettings();
}

class LabProPortPanel extends LabProPanel implements ActionListener {
    private Vector ports = null;
    private JComboBox cbPorts = null;
    private JLabel status = null;
    private LabProSetupPanel setupPanel;
    private int selIndex = -1;
    
    public LabProPortPanel( WidgetModel model, String title,
                            LabProSetupPanel setupPanel ) {
        super( model, title );
        setLayout( new LineLayout() );
        this.setupPanel = setupPanel;
        ports = getPortNames();
        add( cbPorts = new JComboBox( ports ), LineLayout.FIXED );
        cbPorts.addActionListener( this );
        add( new JLabel( "  " ), LineLayout.FIXED );
        add( status = new JLabel( "<not initialized>" ), LineLayout.FILL );
    }

    public void loadSettings() {
        String port = model.getString( "port", "auto" );
        for ( int i=0; i<ports.size(); i++ ) {
            String p = ports.get( i ).toString();
            if ( p.equalsIgnoreCase( port ) ) {
                cbPorts.setSelectedIndex( i );
                return;
            }
        }
        cbPorts.setSelectedIndex( 0 );        
    }

    public void saveSettings() {
        Object port = cbPorts.getSelectedItem();
        if ( port==null )
            model.setString( "port", "auto" );
        else
            model.setString( "port", port.toString() );
    }

    protected Vector getPortNames() {
        Vector v = null;
        try {
            LabProLoader loader = new LabProLoader();
            v = loader.getAllPortNames();
            v.add( 0, "auto" );
            v.add( 0, "off" );
        } catch ( Exception e ) {
            v = new Vector();
            v.add( "off" );
            v.add( "auto" );
        }
        return v;
    }

    public void setStatus( Icon icon, String msg ) {
        if ( status!=null ) {
            status.setIcon( icon );
            status.setText( msg );
        }
    }

    public void actionPerformed( ActionEvent e ) {
        int idx = cbPorts.getSelectedIndex();
        if ( idx!=selIndex ) {
            selIndex = idx;
            String port = null;
            if ( idx==1 )
                port = "auto";
            else if ( idx>1 )
                port = cbPorts.getSelectedItem().toString();
            setupPanel.switchToPort( port );
        }
    }
}

class LabProChannelPanel extends LabProPanel {
    private InputModeSelect channels[] = new InputModeSelect[6];
    private ChannelSelectListener actions[] = new ChannelSelectListener[6];
    //private OscViewButton view[] = new OscViewButton[6];
    private LabProSetupPanel setupPanel;

    public LabProChannelPanel( WidgetModel model, String title,
                               LabProSetupPanel setupPanel ) {
        super( model, title );
        this.setupPanel = setupPanel;
        //Icon oscicon = new ResourceIcon( "images/osc_view.gif" );
        //ButtonGroup bg = new ButtonGroup();
        setLayout( new TableLayout( "ll", 5, 5 ) );
        add( new JLabel( "Analog #1" ) );
        add( channels[0] = new AnalogInputModeSelect( 1 ) );
        //add( view[0] = new OscViewButton( oscicon, channels[0] ) );
        add( new JLabel( "Analog #2" ) );
        add( channels[1] = new AnalogInputModeSelect( 2 ) );
        //add( view[1] = new OscViewButton( oscicon, channels[1] ) );
        add( new JLabel( "Analog #3" ) );
        add( channels[2] = new AnalogInputModeSelect( 3 ) );
        //add( view[2] = new OscViewButton( oscicon, channels[2] ) );
        add( new JLabel( "Analog #4" ) );
        add( channels[3] = new AnalogInputModeSelect( 4 ) );
        //add( view[3] = new OscViewButton( oscicon, channels[3] ) );
        add( new JLabel( "Misc #1" ) );
        add( channels[4] = new MiscChannelModeSelect( 10 ) );
        //add( view[4] = new OscViewButton( oscicon, channels[4] ) );
        add( new JLabel( "Misc #2" ) );
        add( channels[5] = new MiscChannelModeSelect( 11 ) );
        //add( view[5] = new OscViewButton( oscicon, channels[5] ) );

        for ( int i=0; i<channels.length; i++ ) {
            actions[i] = new ChannelSelectListener();
            channels[i].addActionListener( actions[i] );
        }
    }

    public void loadSettings() {
        for ( int i=0; i<channels.length; i++ ) {
            int chan = model.getInt( LabProLoader.getChannelKey( i ), 0 );
            int mode = model.getInt( LabProLoader.getModeKey( i ), 0 );
            if ( chan<=0 )
                continue;
            if ( chan>=10 && mode>0 )
                mode = chan;
            //System.out.println( "< "+LabProLoader.getChannelKey( i )+" = "+chan );
            //System.out.println( "< "+LabProLoader.getModeKey( i )+" = "+mode );
            channels[i].setSelectedMode( mode );
        }
    }

    public void saveSettings() {
        for ( int i=0; i<channels.length; i++ ) {
            int mode = channels[i].getSelectedMode();
            int chan = channels[i].getChannel();
            if ( chan>=10 ) {
                chan = mode;
                mode = (mode==0)?0:1;
            }
            //System.out.println( "> "+LabProLoader.getChannelKey( i )+" = "+chan );
            //System.out.println( "> "+LabProLoader.getModeKey( i )+" = "+mode );
            model.setInt( LabProLoader.getChannelKey( i ), chan );
            model.setInt( LabProLoader.getModeKey( i ), mode );
        }
    }

    protected class OscViewButton extends JButton {
        private InputModeSelect sel;
        
        public OscViewButton( Icon icon, InputModeSelect sel ) {
            super( icon );
            this.sel = sel;
        }

        public InputModeSelect getSelector() {
            return sel;
        }
    }
    
    protected class ChannelSelectListener implements ActionListener {
        private int mode = -1;
        private final static boolean alwaysRestart = true;
        
        public void actionPerformed( ActionEvent e ) {
            int m = -1;
            InputModeSelect sel = null;
            if ( e.getSource() instanceof InputModeSelect ) {
                sel = (InputModeSelect)e.getSource();
            } else {
                OscViewButton b = (OscViewButton)e.getSource();
                sel = b.getSelector();
                mode = -1;
            }
            m = sel.getSelectedMode();
            if ( !alwaysRestart && m==mode )
                return;
            boolean ok = false;
            int ch = sel.getChannel();
            switch ( ch ) {
                case 10:
                case 11:
                    ok = setupPanel.startSampleMode( m, m==0?0:1 );
                    break;
                default:
                    ok = setupPanel.startSampleMode( ch, m );
            }
            if ( ok )
                mode = m;
            else
                mode = -1;
        }
    }
}

class InputModeSelect extends JComboBox {
    private int channel;

    protected int[] getSelectors() {
        return new int[]{ 0 };
    }

    protected String[] getStrings() {
        return new String[]{ "off" };
    }

    public int getChannel() {
        return channel;
    }
    
    public InputModeSelect( int channel ) {
        this.channel = channel;
        String[] modeStrings = getStrings();
        for ( int i=0; i<modeStrings.length; i++ )
            addItem( LocalizedStrings.get( modeStrings[i] ) );
        setSelectedIndex( 0 );
    }

    public int getSelectedMode() {
        int[] modeSelectors = getSelectors();
        int n = getSelectedIndex();
        if ( n>=modeSelectors.length )
            return 0;
        else
            return modeSelectors[n];
    }

    public void setSelectedMode( int mode ) {
        int[] modeSelectors = getSelectors();
        for ( int i=0; i<modeSelectors.length; i++ ) {
            if ( modeSelectors[i]==mode )
                setSelectedIndex( i );
        }
    }
}

class AnalogInputModeSelect extends InputModeSelect {
    private final static String[] modeStrings = {
        "off", "0..5 V", "-10..+10 V", "-10..+10 A"
    };

    private final static int[] modeSelectors = {
        0, 14, 2, 3
    };

    public AnalogInputModeSelect( int channel ) {
        super( channel );
    }

    protected int[] getSelectors() {
        return modeSelectors;
    }

    protected String[] getStrings() {
        return modeStrings;
    }
}

class MiscChannelModeSelect extends InputModeSelect {
    private final static String[] modeStrings = {
        "off", "Sonic", "Digital In", "Digital Out"
    };

    private final static int[] baseChannels = {
        0, 11, 21, 31
    };

    private int[] channels = null;

    public MiscChannelModeSelect( int channel ) {
        super( channel );
        channels = new int[baseChannels.length];
        channels[0] = 0;
        for ( int i=1; i<channels.length; i++ ) {
            channels[i] = baseChannels[i]+channel-10;
        }
    }

    protected int[] getSelectors() {
        return channels;
    }

    protected String[] getStrings() {
        return modeStrings;
    }
}
