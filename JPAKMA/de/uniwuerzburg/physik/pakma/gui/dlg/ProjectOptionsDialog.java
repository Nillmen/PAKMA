package de.uniwuerzburg.physik.pakma.gui.dlg;

import javax.swing.*;
import java.awt.*;
import java.awt.event.*;

import de.uniwuerzburg.physik.pakma.gui.ResourceIcon;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.TextAreaWidget;

public class ProjectOptionsDialog extends AbstractDialog {
    private JLabel lEndzeit = new JLabel( LT( "tEnde" ) );
    private JLabel lStartzeit = new JLabel( LT( "Start value" ) + " t0" );
    private JLabel lZeitschritt = new JLabel( LT( "Increment" ) + " dt" );

    private JTextField tfStartzeit = new JTextField();
    private JTextField tfZeitschritt = new JTextField();
    private JTextField tfEnde = new JTextField();
    private JTextField tfBedingung = new JTextField();
    private JTextField tfZeitschritte = new JTextField();
    private JTextField tfAblage = new JTextField();
    private JTextField tfImplicitVarX = new JTextField( "x" );
    private JTextField tfImplicitVarY = new JTextField( "y" );
    private JTextField tfImplicitVar = new JTextField( "t" );
    private JTextField tfStampStep = new JTextField();

    private COB cbLoopMode = new COB( new String[]{"single run", "endless"} );
    
    private JRadioButton rbEuler = new RB( "Euler", false );
    private JRadioButton rbEulerEnh = new RB( "Euler, enhanced", false );
    private JRadioButton rbRungeKutta = new RB( "Runge-Kutta", false );
    private JRadioButton rbEnde = new RB( "t > tEnde", false );
    private JRadioButton rbBedingung = new RB( "Condition", false );
    private JRadioButton rbOneDim = new RB( "One dimensional", true );
    private JRadioButton rbTwoDim = new RB( "Two dimensional", false );
    private JRadioButton rbDiffQuot = new RB( "Difference quotient", false );
    private JRadioButton rbQuadApprox = new RB( "Quadratic approximation",
                                                false );

    private JCheckBox cbPseudo = new CB( "Pseudo" );
    private JCheckBox cbKommentare = new CB( "Insert commments", false );
    private JCheckBox cbAusgabe = new CB( "Ouput only every" );
    private JCheckBox cbStampClear = new CB( "Clear on start" );
    private JCheckBox cbRunImmediately = new CB( "start script on load",
                                                 false );
    private JCheckBox cbRememberSize = new CB( "restore window size", false );
    private JCheckBox cbAutoScript = new CB( "Model-based script generation",
                                             true );
    private JCheckBox cbModelInAnimation = new CB( "Model in animation panel", false );
    
    private Insets inset1 = new Insets( 5, 5, 0, 5 );
    private Insets inset2 = new Insets( 5, 15, 0, 5 );
    private Insets inset3 = new Insets( 15, 5, 0, 5 );

    private Container pMain = null;
    private TextFormatPane pFormat;

    protected static class RB extends JRadioButton {
        public RB( String label, boolean value ) {
            super( LT( label ), value );
        }
    }

    protected static class CB extends JCheckBox {
        public CB( String label, boolean value ) {
            super( LT( label ), value );
        }

        public CB( String label ) {
            super( LT( label ) );
        }
    }

    protected static class COB extends JComboBox {
        public COB( String[] values, int sel ) {
            for ( int i=0; i<values.length; i++ )
                addItem( LT( values[i] ) );
            select( sel );
        }

        public COB( String[] values ) {
            this( values, 0 );
        }

        public void select( int index ) {
            try {
                setSelectedIndex( index );
            } catch ( Exception e ) {
            }
        }
    }
    
    public ProjectOptionsDialog( WidgetModel model ) {
        super( model );
        setTitle( LT( "Project options" ) );
        initMainPane();
        pack();
        setAllValues();
    }

    public void initMainPane() {
        JTabbedPane tabbedPane = new JTabbedPane( JTabbedPane.TOP );
        JPanel p;
        getMainPane().add( tabbedPane );
        p = initGeneralOptionsTab();
        tabbedPane.addTab( LT( "General" ),
                           new ResourceIcon( "images/optionview.gif" ),
                           p, null );
        p = initModelOptionsTab();
        tabbedPane.addTab( LT( "Calculation" ),
                           new ResourceIcon( "images/modelview.gif" ),
                           p, null );
        tabbedPane.setSelectedIndex( 0 );
    }

    protected JPanel initGeneralOptionsTab() {
        JPanel p, panel = new JPanel();
        JPanel tmp;

        panel.setLayout( new GridBagLayout() );

        // ----
        panel.add( p = createSubPanel( "Loading" ),
                   new GridBagConstraints( 0, 0, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0 ) );
        p.add( cbRunImmediately,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );
        p.add( cbRememberSize,
               new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );
        // ----
        panel.add( p = createSubPanel( "Script" ),
                   new GridBagConstraints( 1, 0, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0 ) );
        p.add( cbAutoScript,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );

        tmp = new JPanel( new LineLayout() );
        tmp.add( new JLabel( LT( "Looped execution: " )+" " ) );
        tmp.add( cbLoopMode );
        p.add( tmp,
               new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );
        
        p.add( pFormat = new TextFormatPane( TextAreaWidget.ATTR_NUMBER_FORMAT,
                                             LT( "Number format" ) ),
               new GridBagConstraints( 0, 2, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );
        
        // ----

        panel.add( p = createSubPanel( "Stamping" ),
                   new GridBagConstraints( 0, 1, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0 ) );
        tmp = new JPanel( new LineLayout() );
        tmp.add( new JLabel( LT( "every" )+" " ) );
        tmp.add( tfStampStep );
        tmp.add( new JLabel( " "+LT( "steps" ) ) );
        p.add( tmp,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );        
        tmp = new JPanel( new LineLayout() );
        tmp.add( cbStampClear );
        p.add( tmp,
               new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );

        // ----

        panel.add( p = createSubPanel( "Modeling" ),
                   new GridBagConstraints( 1, 1, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0 ) );
        p.add( cbModelInAnimation,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0 ) );

        return panel;
    }

    protected JPanel initModelOptionsTab() {
        JPanel p, panel = new JPanel();
        panel.setLayout(new GridBagLayout());

        // ----
        panel.add( p = createSubPanel( "Integration method" ),
                   new GridBagConstraints( 0, 0, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( rbEuler,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( cbPseudo,
               new GridBagConstraints( 1, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( rbEulerEnh,
               new GridBagConstraints( 0, 1, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( rbRungeKutta,
               new GridBagConstraints( 0, 2, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JPanel(),
               new GridBagConstraints( 0, 2, 2, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );
        // ----
        panel.add( p = createSubPanel( "Settings" ),
                   new GridBagConstraints( 1, 1, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( lStartzeit,
               new GridBagConstraints( 0, 0, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( tfStartzeit,
               new GridBagConstraints( 1, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( lZeitschritt,
               new GridBagConstraints( 0, 1, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( tfZeitschritt,
               new GridBagConstraints( 1, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JPanel(),
               new GridBagConstraints( 0, 2, 2, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );
        // ----
        panel.add( p = createSubPanel( "Abort condition" ),
                   new GridBagConstraints( 0, 2, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( rbEnde,
               new GridBagConstraints( 0, 0, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( lEndzeit,
               new GridBagConstraints( 0, 1, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset2, 0, 0) );
        p.add( tfEnde,
               new GridBagConstraints( 1, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( rbBedingung,
               new GridBagConstraints( 0, 2, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( tfBedingung,
               new GridBagConstraints( 0, 3, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset2, 0, 0) );
        p.add( new JPanel(),
               new GridBagConstraints( 0, 4, 2, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );
        // ----
        panel.add( p = createSubPanel( "Differentiation method" ),
                   new GridBagConstraints( 0, 1, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( rbDiffQuot,
               new GridBagConstraints( 0, 0, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( rbQuadApprox,
               new GridBagConstraints( 0, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JPanel(),
               new GridBagConstraints( 0, 2, 1, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );
        // ----
        panel.add( p = createSubPanel( "Implicit variable(s)" ),
                   new GridBagConstraints( 1, 0, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( rbOneDim,
               new GridBagConstraints( 0, 0, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JLabel( LT( "Implicit variable" ) ),
               new GridBagConstraints( 0, 1, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset2, 0, 0) );
        p.add( tfImplicitVar,
               new GridBagConstraints( 1, 1, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JPanel(),
               new GridBagConstraints( 0, 4, 2, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );
        // ----
        panel.add( p = createSubPanel( "Additional settings" ),
                   new GridBagConstraints( 1, 2, 1, 1, 1.0, 1.0,
                                           GridBagConstraints.NORTHWEST,
                                           GridBagConstraints.BOTH,
                                           inset1, 0, 0) );
        p.add( cbAusgabe,
               new GridBagConstraints( 0, 0, 3, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( tfZeitschritte,
               new GridBagConstraints( 0, 1, 2, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset2, 0, 0) );
        p.add( new JLabel( LT( "Time steps" ) ),
               new GridBagConstraints( 2, 1, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset1, 0, 0) );
        p.add( new JLabel( LT( "Realtime factor" ) ),
               new GridBagConstraints( 0, 2, 1, 1, 0.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset3, 0, 0) );
        p.add( tfAblage,
               new GridBagConstraints( 2, 2, 1, 1, 1.0, 0.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.HORIZONTAL,
                                       inset3, 0, 0) );
        // ----
        p.add( new JPanel(),
               new GridBagConstraints( 0, 3, 3, 1, 1.0, 1.0,
                                       GridBagConstraints.NORTHWEST,
                                       GridBagConstraints.BOTH,
                                       inset1, 0, 0) );

        ButtonGroup bg = new ButtonGroup();
        bg.add( rbEuler );
        bg.add( rbEulerEnh );
        bg.add( rbRungeKutta );
        bg = new ButtonGroup();
        bg.add( rbEnde );
        bg.add( rbBedingung );
        bg = new ButtonGroup();
        bg.add( rbDiffQuot );
        bg.add( rbQuadApprox );

        // ActionListener fuer die RadioButtons
        cbPseudo.setEnabled( rbEuler.isSelected() );

        tfImplicitVar.addKeyListener( new KeyAdapter() {
            public void keyReleased( KeyEvent e ) {
                refreshImplicitVariable();
            }
        } );

        ActionListener alEnablePseudo = new ActionListener() {
            public void actionPerformed( ActionEvent e ) {
                cbPseudo.setEnabled( rbEuler.isSelected() );
            }
        };

        rbEuler.addActionListener( alEnablePseudo );
        rbEulerEnh.addActionListener( alEnablePseudo );
        rbRungeKutta.addActionListener( alEnablePseudo );
        return panel;
    }
    
    /**
     *  Implizite Variable anpassen
     **/
    public void refreshImplicitVariable () {
        lEndzeit.setText( tfImplicitVar.getText() + "Ende" );
        rbEnde.setText( tfImplicitVar.getText()
                        +" > "+tfImplicitVar.getText()+"Ende" );
        lStartzeit.setText( LT( "Start value" )+" "
                        +tfImplicitVar.getText()+"0" );
        lZeitschritt.setText( LT( "Increment" )+" d"
                        +tfImplicitVar.getText() );
    }

    protected int getInt( JTextField tf, int defValue ) {
        int val = defValue;
        try {
            val = Integer.parseInt( tf.getText() );
        } catch ( Exception e ) {
        }
        return val;
    }

    /**
     * Schreibt die Werte ins Model zurueck
     **/
    public void getAllValues() {
        Document doc = model.getDocument();
        try {
            if ( doc!=null )
                doc.beginTransaction();
            model.setInt( SettingsModel.ATTR_STAMP_STEP,
                          getInt( tfStampStep, 0 ) );
            model.setBoolean( SettingsModel.ATTR_STAMP_CLEAR,
                              cbStampClear.isSelected() );
            model.setBoolean( SettingsModel.ATTR_AUTO_SCRIPT,
                              cbAutoScript.isSelected() );
            model.setBoolean( SettingsModel.ATTR_RESTORE_FRAME_SIZE,
                              cbRememberSize.isSelected() );

            model.setInt( SettingsModel.ATTR_PSEUDO_OPTION,
                          cbPseudo.isSelected() ? 1 : 0 );
            model.setString( SettingsModel.ATTR_START_TIME,
                             tfStartzeit.getText() );
            model.setString( SettingsModel.ATTR_TIME_STEP,
                             tfZeitschritt.getText() );
            model.setString( SettingsModel.ATTR_END_TIME,
                             tfEnde.getText() );
            model.setString( SettingsModel.ATTR_BREAK_CONDITION,
                             tfBedingung.getText() );
            model.setString( SettingsModel.ATTR_IMPLICIT_VARIABLE,
                             tfImplicitVar.getText() );
            model.setString( SettingsModel.ATTR_CORE_TIME_SPEED_UP,
                             tfAblage.getText() );
            model.setString( SettingsModel.ATTR_STEPS,
                             tfZeitschritte.getText () );

            int diff = 0;
            if ( rbDiffQuot.isSelected() == true )
                diff = 0;
            else if ( rbQuadApprox.isSelected() == true )
                diff = 1;

            if ( rbEuler.isSelected() == true )
                model.setInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION,
                              0 + diff * 3 );
            else if ( rbEulerEnh.isSelected() == true )
                model.setInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION,
                              1 + diff * 3 );
            else if ( rbRungeKutta.isSelected() == true )
                model.setInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION,
                              2 + diff * 3 );
            if ( ( cbPseudo.isSelected() ) && ( cbPseudo.isEnabled() ) ) {
                if ( diff == 1 ) model.setInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION, 7 );
                else model.setInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION, 6 );
            }

            model.setInt( SettingsModel.ATTR_BREAK_OPTION,
                          rbEnde.isSelected()?0:1 );

            model.setInt( SettingsModel.ATTR_STEPS_OPTION,
                          cbAusgabe.isSelected()?1:0 );

            int idx = cbLoopMode.getSelectedIndex();
            model.setInt( SettingsModel.ATTR_RUN_LOOP, idx<0?0:idx );

            model.setBoolean( SettingsModel.ATTR_AUTO_START,
                              cbRunImmediately.isSelected() );
            model.setBoolean( SettingsModel.ATTR_MODEL_IN_ANIMATION,
                              cbModelInAnimation.isSelected() );
            pFormat.saveProperties( model );
        } finally {
            if ( doc!=null )
                doc.endTransaction();
            // ChangeEvent ausloesen:
            doc.put( model );
        }
    }

    protected void setText( JTextField tf, String key ) {
        tf.setText( model.getString( key ) );
    }

    protected void setText( JTextField tf, String key, String devValue ) {
        tf.setText( model.getString( key, devValue ) );
    }

    protected void setCheck( JCheckBox cb, String key ) {
        cb.setSelected( model.getBoolean( key ) );
    }

    protected void setCheck( JCheckBox cb, String key, boolean defValue ) {
        cb.setSelected( model.getBoolean( key, defValue ) );
    }

    /**
     * Liest die Werte aus dem Model und weist sie den GuiElementen zu.
     **/
    public void setAllValues() {
        setText( tfStampStep, SettingsModel.ATTR_STAMP_STEP, "0" );
        setCheck( cbStampClear, SettingsModel.ATTR_STAMP_CLEAR );
        setCheck( cbAutoScript, SettingsModel.ATTR_AUTO_SCRIPT, true );
        setCheck( cbRunImmediately, SettingsModel.ATTR_AUTO_START, false );
        setCheck( cbRememberSize, SettingsModel.ATTR_RESTORE_FRAME_SIZE, true );
        setCheck( cbModelInAnimation, SettingsModel.ATTR_MODEL_IN_ANIMATION, false );

        setText( tfStartzeit, SettingsModel.ATTR_START_TIME );
        setText( tfZeitschritt, SettingsModel.ATTR_TIME_STEP );
        setText( tfEnde, SettingsModel.ATTR_END_TIME );
        setText( tfBedingung, SettingsModel.ATTR_BREAK_CONDITION );
        setText( tfImplicitVar, SettingsModel.ATTR_IMPLICIT_VARIABLE );
        refreshImplicitVariable();
        setText( tfAblage, SettingsModel.ATTR_CORE_TIME_SPEED_UP );
        setText( tfZeitschritte, SettingsModel.ATTR_STEPS );
        
        cbPseudo.setSelected ( false );
		        
        switch ( model.getInt( SettingsModel.ATTR_CORE_PROGRAM_OPTION ) ) {
        case 0:
            cbPseudo.setEnabled ( true );
            rbEuler.setSelected( true );
            rbDiffQuot.setSelected( true );
            break;
        case 1:
            rbEulerEnh.setSelected( true );
            rbDiffQuot.setSelected( true );
            break;
        case 2:
            rbRungeKutta.setSelected( true );
            rbDiffQuot.setSelected( true );
            break;
        case 3:
           cbPseudo.setEnabled ( true );		
            rbEuler.setSelected( true );
            rbQuadApprox.setSelected( true );
            break;
        case 4:
            rbEulerEnh.setSelected( true );
            rbQuadApprox.setSelected( true );
            break;
        case 5:
            rbRungeKutta.setSelected( true );
            rbQuadApprox.setSelected( true );
            break;
        case 6:
            rbEuler.setSelected( true );
            rbDiffQuot.setSelected( true );
            cbPseudo.setEnabled ( true );
            cbPseudo.setSelected ( true );
            break;
        case 7:
            rbEuler.setSelected( true );
            rbQuadApprox.setSelected( true );
            cbPseudo.setEnabled ( true );		
            cbPseudo.setSelected ( true );
            break;
        }

        switch ( model.getInt( SettingsModel.ATTR_BREAK_OPTION ) ) {
        case 0:
            rbEnde.setSelected( true );
            break;
        case 1:
            rbBedingung.setSelected( true );
            break;
        }

        switch ( model.getInt( SettingsModel.ATTR_STEPS_OPTION )  ) {
        case 0:
            cbAusgabe.setSelected( false );
            break;
        case 1:
            cbAusgabe.setSelected( true );
            break;
        }

        cbLoopMode.select( model.getInt( SettingsModel.ATTR_RUN_LOOP ) );
        pFormat.loadProperties( model );
    }
}
