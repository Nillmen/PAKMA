//
//  MeasleControlCenter.java
//  jpakma
//
//  Created by Stefan Schoenberger on Mon Mar 03 2003.
//  Copyright (c) 2003 Uni Wuerzburg. All rights reserved.
//

package de.uniwuerzburg.physik.pakma.measle;

import java.awt.*;
import java.awt.event.*;
import java.util.*;
import java.io.*;
import java.text.DateFormat;
import javax.swing.*;
import javax.swing.event.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.gui.action.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.measle.util.*;
import de.uniwuerzburg.physik.pakma.measle.dev.*;
import de.uniwuerzburg.physik.pakma.pme.script.PASCLInterpreter;

class DevSetupContainer extends JTabbedPane implements OscilloscopeDataSource {
    protected DevSetupPanel currentPanel = null;

    public DevSetupContainer() {
    }

    public void addTab( DevSetupPanel panel ) {
        addTab( Application.LT( panel.getTitle() ), panel );
    }
    
    public double getCurrentValueForOscilloscope( long time ) {
        if ( currentPanel!=null )
            return currentPanel.getCurrentValueForOscilloscope( time );
        else
            return 0.0;
    }

    public void loadSettings() {
        for ( int i=0; i<getTabCount(); i++ ) {
            DevSetupPanel panel = null;
            try {
                panel = (DevSetupPanel)getComponentAt( i );
            } catch ( Exception e ) {
                continue;
            }
            panel.loadSettings();
        }
    }

    public void saveSettings() {
        for ( int i=0; i<getTabCount(); i++ ) {
            DevSetupPanel panel = null;
            try {
                panel = (DevSetupPanel)getComponentAt( i );
            } catch ( Exception e ) {
                continue;
            }
            panel.saveSettings();
        }
    }

    public void setup() {
        currentPanel = null;
        for ( int i=0; i<getTabCount(); i++ ) {
            DevSetupPanel panel = null;
            try {
                panel = (DevSetupPanel)getComponentAt( i );
            } catch ( Exception e ) {
                continue;
            }
            panel.setup();
            if ( currentPanel==null )
                currentPanel = panel;
        }
        addChangeListener( new TabListener() );
    }

    public void tidyup() {
        for ( int i=0; i<getTabCount(); i++ ) {
            DevSetupPanel panel = null;
            try {
                panel = (DevSetupPanel)getComponentAt( i );
            } catch ( Exception e ) {
                continue;
            }
            panel.tidyup();
        }
    }
    
    class TabListener implements ChangeListener {
        public void stateChanged( ChangeEvent e ) {
            JTabbedPane source = (JTabbedPane)e.getSource();
            try {
                currentPanel = (DevSetupPanel)source.getSelectedComponent();
            } catch ( Exception ex ) {
                currentPanel = null;
            }
        }
    }
}

public class MeasleControlCenter extends JFrame {
    private final static boolean DEBUG = false;
    private final static String FRAME_TITLE = "Measurement Control";
    public final static String MODEL_MCC = BufferedMeasleManager.MODEL_MEASUREMENTS;
    public final static String ATTR_HISTORY = "use_history";
    public final static String ATTR_SAVE_HISTORY = "save_history";
    public final static String ATTR_HISTORY_BUFFER = "history_buffer";
    private DevSetupContainer tabs;
    private LabProSetupPanel labPro;
    private MouseMeasureSetupPanel mouse;
    private SMCPDeviceSetupPanel smcp;
    private Oscilloscope osc;
    private Document doc;
    private MeasleDataSourcePanel mds;

    public MeasleControlCenter( Document doc ) {
        setDocument( doc );
        setDefaultCloseOperation( WindowConstants.DISPOSE_ON_CLOSE );
        setTitle( Application.LT( FRAME_TITLE ) );
        Container panel = getContentPane();
        panel.setLayout( new BorderLayout() );

        JTabbedPane tab1 = new JTabbedPane();
        panel.add( tab1, BorderLayout.CENTER );
        /*
        MeasleOptionsPanel mop = new MeasleOptionsPanel( this );
        tab1.addTab( Application.LT( "Options" ), mop );
        */
        mds = new MeasleDataSourcePanel( this );
        tab1.addTab( Application.LT( "Data Source" ), mds );
        JPanel p = new JPanel( new BorderLayout() );
        tab1.addTab( Application.LT( "Devices" ), p );
        tabs = new DevSetupContainer();
        p.add( tabs, BorderLayout.CENTER );
        JPanel oscp = new JPanel( new BorderLayout() );
        osc = new Oscilloscope( tabs, 10 );
        osc.setRange( 60.0 );
        osc.setPreferredSize( new Dimension( 180, 100 ) );
        oscp.add( osc, BorderLayout.CENTER );
        oscp.add( new OscRange( osc ), BorderLayout.SOUTH );
        p.add( new TitledPanel( Application.LT( "Oscilloscope" ), oscp ),
               BorderLayout.SOUTH );

        // Panels erzeugen
        labPro = new LabProSetupPanel( this );
        tabs.addTab( labPro );
        mouse = new MouseMeasureSetupPanel( this );
        tabs.addTab( mouse );
        smcp = new SMCPDeviceSetupPanel( this );
        tabs.addTab( smcp );

        // Ok/Cancel-Knoepfe
        JPanel bottom = new JPanel( new BorderLayout() );
        JPanel buttons = new JPanel();
        JButton btn;
        buttons.add( btn = new JButton( Application.LT( "Cancel" ) ) );
        btn.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ) {
                close( false );
            }} );
        buttons.add( btn = new JButton( Application.LT( "Ok" ) ) );
        btn.addActionListener( new ActionListener(){
            public void actionPerformed( ActionEvent e ) {
                close( true );
            }} );
        bottom.add( buttons, BorderLayout.CENTER );
        panel.add( bottom, BorderLayout.SOUTH );

        //mop.setup();
        mds.setup();
        tabs.setup();
        pack();

        loadSettings();
        Dimension screen = Toolkit.getDefaultToolkit().getScreenSize();
        setLocation( (int)(screen.getWidth()-getWidth())/2,
                     (int)(screen.getHeight()-getHeight())/2 );
        setVisible( true );
        addWindowListener( new ExitListener() );
        osc.start();
    }

    public void setDocument( Document doc ) {
        this.doc = doc;
    }

    public Document getDocument() {
        return doc;
    }

    protected void loadSettings() {
        doc.remove( "MCC_SETTINGS" ); // Altes Model entfernen
        if ( !doc.contains( MeasleControlCenter.MODEL_MCC ) )
            doc.put( new Model( doc, MeasleControlCenter.MODEL_MCC ) );
        mds.loadSettings();
        tabs.loadSettings();
    }

    protected void saveSettings() {
        if ( !doc.contains( MeasleControlCenter.MODEL_MCC ) )
            doc.put( new Model( doc, MeasleControlCenter.MODEL_MCC ) );
        mds.saveSettings();
        tabs.saveSettings();
    }

    protected void close( boolean save ) {
        if ( save )
            saveSettings();
        mds.tidyup();
        tabs.tidyup();
        setVisible( false );
        osc.stop();
        dispose();
    }

    protected class TitledPanel extends JPanel {
        public TitledPanel( String title, Component comp ) {
            if ( title!=null )
                setBorder( BorderFactory.createTitledBorder( title ) );
            setLayout( new BorderLayout() );
            add( comp, BorderLayout.CENTER );
        }
    }
    
    protected class ExitListener extends WindowAdapter {
        public void windowClosing( WindowEvent event ) {
            close( false );
        }
    }

    protected class OscRange extends JPanel {
        private Oscilloscope osc;
        private ButtonGroup bg;
        
        public OscRange( Oscilloscope osc ) {
            this.osc = osc;
            setLayout( new LineLayout() );
            bg = new ButtonGroup();
            JRadioButton b;
            add( new JLabel(), LineLayout.FILL );
            add( new JLabel( Application.LT( "Range: " ) ), LineLayout.FIXED );
            add( new RangeButton( 0.1, "0.1" ), LineLayout.FIXED );
            add( new RangeButton( 1.0, "1" ), LineLayout.FIXED );
            add( new RangeButton( 10.0, "10" ), LineLayout.FIXED );
            add( b = new RangeButton( 100.0, "100" ), LineLayout.FIXED );
            add( new RangeButton( 1000.0, "1000" ), LineLayout.FIXED );
            add( new JLabel(), LineLayout.FILL );
            b.doClick();
        }

        protected class RangeButton extends JRadioButton {
            private double v;
            public RangeButton( double value, String label ) {
                bg.add( this );
                v = value;
                setText( label );
                addActionListener( new ActionListener() {
                    public void actionPerformed( ActionEvent e ) {
                        osc.setRange( v );
                    }
                } );
            }
        }
    }
}

// Data source panel
class MeasleDataSourcePanel extends JPanel implements Subscriber {
    private final static boolean DEBUG = false;
    private JCheckBox cbHistory = new JCheckBox( Application.LT( "enable history buffer" ) );
    private MeasleControlCenter mcc;
    private BufferedMeasleManager bm = null;
    private int dataSource = -1;
    private boolean buffered = true;
    private JRadioButton[] sourceButtons = new JRadioButton[5];
    private JLabel[] sourceLabels = new JLabel[5];
    private BufferButtons[] bufferButtons = new BufferButtons[4];
    private JTextPane bufferInfo = new JTextPane();
    private boolean loadCompleted = false;

    public MeasleDataSourcePanel( MeasleControlCenter mcc ) {
        this.mcc = mcc;
        bm = Application.getMeasleManager();
        NotificationCenter.sharedCenter().subscribe( this, PASCLInterpreter.NOTIFY_SCRIPT_STOP );
        bufferInfo.setContentType( "text/html" );
        //bufferInfo.setEditable( false );
    }

    protected void finalize() throws Throwable {
        super.finalize();
        NotificationCenter.sharedCenter().unsubscribe( this, PASCLInterpreter.NOTIFY_SCRIPT_STOP );
    }

    public void notificationEvent( Object source, String notification, Object data ) {
        if ( DEBUG )
            System.out.println( "MeasleDataSourcePanel.notificationEvent: "+notification );
        if ( bm==null )
            return;
        for ( int i=0; i<4; i++ ) {
            MeasurementBuffer mb = bm.getBuffer( i );
            sourceLabels[i+1].setText( bufferInfo( mb ) );
            sourceButtons[i+1].setEnabled( mb!=null );
            bufferButtons[i].setEnabled( mb!=null );
        }
        updateLongBufferInfo();
    }

    protected void updateDialog() {
        notificationEvent( this, null, null );
    }

    protected String bufferInfo( MeasurementBuffer mb ) {
        String text;
        if ( mb!=null )
            text = mb.size()+" "+Application.LT( "values" )+", "
                +DateFormat.getInstance().format( mb.date() );
        else
            text = Application.LT( "unused" );
        return text;
    }

    protected void updateLongBufferInfo() {
        String info = null;
        if ( dataSource<0 )
            info = longBufferInfo( null );
        else
            info = longBufferInfo( bm.getBuffer( dataSource ) );
        if ( info==null )
            info = "";
        //bufferInfo.setEditable( true );
        bufferInfo.setText( info );
        //bufferInfo.setEditable( false );
    }

    protected String longBufferInfo( MeasurementBuffer mb ) {
        StringBuffer text = new StringBuffer();
        text.append( "<html><font face=\"sans-serif\"><font size=\"-1\">" );
        text.append( "<b>"+Application.LT( "Count" ) + ":</b> " );
        if ( mb!=null )
            text.append( mb.size() + Application.LT( "values" ) );
        text.append( "<br>" );
        text.append( "<b>"+Application.LT( "Timebase" ) + ":</b> " );
        if ( mb!=null )
            text.append( mb.getTimebase() + " ms" );
        text.append( "<br>" );
        text.append( "<b>"+Application.LT( "Date" ) +":</b> " );
        if ( mb!=null )
            text.append( DateFormat.getInstance().format( mb.date() ) );
        text.append( "<br>" );
        text.append( "<b>"+Application.LT( "Channels" ) +":</b> " );
        if ( mb!=null ) {
            Vector v = mb.getChannels();
            for ( int i=0; i<v.size(); i++ ) {
                if ( i>0 )
                    text.append( ", " );
                text.append( v.get( i ).toString() );
            }
        }
        return text.toString();
    }    

    public void loadSettings() {
        Document doc = mcc.getDocument();
        if ( doc==null )
            return;
        Model m = doc.get( MeasleControlCenter.MODEL_MCC );
        if ( m==null )
            doc.put( m = new Model( doc, MeasleControlCenter.MODEL_MCC ) );
        cbHistory.setSelected( buffered = m.getBoolean( MeasleControlCenter.ATTR_HISTORY, true ) );
        dataSource = m.getInt( MeasleControlCenter.ATTR_HISTORY_BUFFER, -1 );
        if ( dataSource<-1 || dataSource>4 )
            dataSource = -1;
        sourceButtons[dataSource+1].setSelected( true );
        updateLongBufferInfo();
        loadCompleted = true;
    }

    public void saveSettings() {
        // weiß der Kuckuck... saveSettings wird noch vor loadSettings
        // aufgefrufen *grrr*
        if ( !loadCompleted )
            return;
        Document doc = mcc.getDocument();
        Model m = doc.get( MeasleControlCenter.MODEL_MCC );
        if ( m==null )
            doc.put( m = new Model( doc, MeasleControlCenter.MODEL_MCC ) );
        try {
            m.beginTransaction();
            m.setBoolean( MeasleControlCenter.ATTR_HISTORY, buffered = cbHistory.isSelected() );
            m.setInt( MeasleControlCenter.ATTR_HISTORY_BUFFER, dataSource );
        } finally {
            m.endTransaction();
        }
    }

    public void setup() {
        JLabel dummy = new JLabel( "" );
        JCheckBox cb;

        setLayout( new TableLayout( "f" ) );

        JPanel p = new JPanel( new TableLayout( "f" ) );
        p.setBorder( BorderFactory.createTitledBorder( Application.LT( "Source selection" ) ) );

        JPanel buffers = new JPanel( new TableLayout( "frl", 5, 5 ) );
        ButtonGroup bg = new ButtonGroup();
        
        sourceButtons[0] = new JRadioButton( Application.LT( "Measuring device" ) );
        sourceButtons[0].addItemListener( new MeasleSelection( -1 ) );
        bg.add( sourceButtons[0] );
        buffers.add( sourceButtons[0] );
        buffers.add( sourceLabels[0] = dummy );
        buffers.add( new JLabel( "" ) );

        for ( int i=0; i<4; i++ ) {
            MeasurementBuffer mb = bm.getBuffer( i );
            sourceButtons[i+1] = new JRadioButton( Application.LT( "Buffer #" )+String.valueOf( i+1 )+": " );
            buffers.add( sourceButtons[i+1] );
            bg.add( sourceButtons[i+1] );
            sourceButtons[i+1].addItemListener( new MeasleSelection( i ) );
            sourceButtons[i+1].setEnabled( mb!=null );
            sourceLabels[i+1] = new JLabel( bufferInfo( mb ) );
            buffers.add( sourceLabels[i+1] );
            buffers.add( bufferButtons[i] = new BufferButtons( i ) );
            bufferButtons[i].setEnabled( mb!=null );
        }
        p.add( buffers );
        JPanel info = new JPanel( new TableLayout( "f" ) );
        info.setBorder( BorderFactory.createTitledBorder( Application.LT( "Description" ) ) );
        info.add( bufferInfo );
        p.add( info );
        add( p );

        p = new JPanel( new TableLayout( "f", 5, 5 ) );
        p.setBorder( BorderFactory.createTitledBorder( Application.LT( "Options" ) ) );
        p.add( cbHistory );
        cbHistory.addItemListener( new SaveOptions() );
        add( p );
    }

    private class MeasleSelection implements ItemListener {
        protected int idx;
        
        public MeasleSelection( int i ) {
            idx = i;
        }

        public void itemStateChanged( ItemEvent e ) {
            if ( !loadCompleted )
                return;
            if ( bm!=null && e.getStateChange()==ItemEvent.SELECTED ) {
                if ( idx<0 )
                    bm.realMeasurement( buffered );
                else
                    bm.replayBufferedMeasurement( idx );
                dataSource = idx;
                updateLongBufferInfo();
                saveSettings();
            }
        }
    }

    private static final Insets margins = new Insets( 0, 0, 0, 0 );

    private class BufferButtons extends JPanel {
        protected int idx;
        protected JButton load, save, erase;

        public void setEnabled( boolean e ) {
            save.setEnabled( e );
            erase.setEnabled( e );
        }

        public BufferButtons( int i ) {
            idx = i;
            setLayout( new TableLayout( "lll" ) );
            add( load = buttonWithIcon( "images/mcc_load.gif", "Load pmf file" ) );
            add( save = buttonWithIcon( "images/mcc_save.gif", "Save this buffer to disk" ) );
            add( erase = buttonWithIcon( "images/mcc_erase.gif", "Clear this buffer" ) );
            save.addActionListener( new SaveAction() );
            load.addActionListener( new LoadAction() );
            erase.addActionListener( new EraseAction() );
        }

        private JButton setupButton( JButton b, String tooltip ) {
            if ( Application.getJavaVersion()<1400 )
                b.setMargin( margins );
            b.setVerticalTextPosition( JButton.BOTTOM );
            b.setHorizontalTextPosition( JButton.CENTER );
            if ( tooltip!=null )
                b.setToolTipText( Application.LT( tooltip ) );
            return b;
        }
    
        private JButton button( String s, String tooltip ) {
            return setupButton( new JButton( s ), tooltip );
        }

        private JButton buttonWithIcon( String iconRes, String tooltip ) {
            return setupButton( new JButton( new ResourceIcon( iconRes ) ), 
                                tooltip );
        }

        private class EraseAction extends FileAction {
            public void actionPerformed( ActionEvent e ) {
                MeasurementBuffer bf = bm.getBuffer( idx );
                if ( bf!=null ) {
                    bm.setBuffer( idx, null );
                    updateDialog();
                }
            }
        }        

        private class SaveAction extends FileAction {
            public void actionPerformed( ActionEvent e ) {
                MeasurementBuffer bf = bm.getBuffer( idx );
                if ( bf==null )
                    return;
                File f = getOutputFile( LT( "JPAKMA Measurement Files (*.pmf)|pmf" ) );
                if ( f!=null ) {
                    try {
                        bf.saveToFile( f );
                    } catch( Exception saveEx ) {
                        System.out.println( "Saving pmf failed: "+saveEx ); 
                    }
                }
            }
        }        

        private class LoadAction extends FileAction {
            public void actionPerformed( ActionEvent e ) {
                File f = getInputFile( LT( "JPAKMA Measurement Files (*.pmf)|pmf" ) );
                if ( f!=null ) {
                    try {
                        MeasurementBuffer bf = MeasurementBuffer.loadFromFile( f );
                        bm.setBuffer( idx, bf );
                        updateDialog();
                    } catch( Exception loadEx ) {
                        System.out.println( "Loading pmf failed: "+loadEx ); 
                    }
                }
            }
        }        
    }
    
    private class SaveOptions implements ItemListener {
        public void itemStateChanged( ItemEvent e ) {
            saveSettings();
            if ( dataSource<0 )
                bm.realMeasurement( buffered );
        }
    }
    
    public void tidyup() {
    }
    
    public String getTitle() {
        return "Data Source";
    }
}

// General options panel
class MeasleOptionsPanel extends JPanel {
    private JCheckBox cbParallel = new JCheckBox( Application.LT( "triggered by model calculations" ) );
    private JLabel lParallel = new JLabel( Application.LT( "(time step must be greater than or equal to 25 ms)" ) );
    private JCheckBox cbBlock = new JCheckBox( Application.LT( "independant from model calculations" ) );
    private JLabel lBlock = new JLabel( Application.LT( "(channels of only one device possible)" ) );
    private JLabel lTiming1 = new JLabel( Application.LT( "time step:  " ) );
    private JLabel lTiming2 = new JLabel( Application.LT( " x 100 µs" ) );
    private JTextField tfTiming = new JTextField( 12 );
    private MeasleControlCenter mcc;
    
    public MeasleOptionsPanel( MeasleControlCenter mcc ) {
        this.mcc = mcc;
    }
    
    public void loadSettings() {
    }
    
    public void saveSettings() {
    }
    
    public void setup() {
         setLayout( new TableLayout( "f" ) );
         
         JPanel p = new JPanel( new TableLayout( "f", 5, 5 ) );
         ButtonGroup bg = new ButtonGroup();
         p.setBorder( BorderFactory.createTitledBorder( Application.LT( "Measurement" ) ) );
         p.add( cbParallel );
         p.add( lParallel );
         bg.add( cbParallel );
         p.add( cbBlock );
         p.add( lBlock );
         bg.add( cbBlock );
         JPanel pTiming = new JPanel();
         pTiming.add( lTiming1 );
         pTiming.add( tfTiming );
         pTiming.add( lTiming2 );
         p.add( pTiming );
         add( p );
    }
    
    public void tidyup() {
    }
    
    public String getTitle() {
        return "Settings";
    }
}

// Dummy-Panels
class MouseMeasureSetupPanel extends DevSetupPanel {
    private int n = 0;
    
    public MouseMeasureSetupPanel( MeasleControlCenter mcc ) {
        super( mcc );
    }

    public double getCurrentValueForOscilloscope( long time ) {
        double t = n++/180.0*Math.PI;
        double val = Math.sin( t+t )+(Math.random()-0.5)/3.0;
        if ( n==360 )
            n = 0;
        return val*25.0;
    }
    
    public String getTitle() {
        return "Mouse";
    }
}

class SMCPDeviceSetupPanel extends DevSetupPanel {
    public SMCPDeviceSetupPanel( MeasleControlCenter mcc ) {
        super( mcc );
    }

    public String getTitle() {
        return "SMCP";
    }
}
