package de.uniwuerzburg.physik.pakma.gui.dlg;

import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Container;
import java.awt.Dimension;
import java.awt.GridBagLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;

import javax.swing.JButton;
import javax.swing.JCheckBox;
import javax.swing.JColorChooser;
import javax.swing.JComboBox;
import javax.swing.JDialog;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTabbedPane;
import javax.swing.JTextField;
import javax.swing.border.TitledBorder;

import de.uniwuerzburg.physik.pakma.gui.util.*;
import de.uniwuerzburg.physik.pakma.gui.*;
import de.uniwuerzburg.physik.pakma.model.*;
import de.uniwuerzburg.physik.pakma.util.*;
import de.uniwuerzburg.physik.pakma.gui.widget.graphwidget.*;

public class SkalenProperties extends JDialog
{
	private JLabel lName = new JLabel( LT( "Name of this scale" ) );
	private JTextField tName = new JTextField(12);

	private JTabbedPane tabbedPane;
	
	private JLabel lPosX = new JLabel( LT( "x-axis position" ) );
	private JLabel lPosY = new JLabel( LT( "y-axis position" ) );
	private JLabel lAchsenFarbe = new JLabel( LT( "Axes color" ) );
	private JLabel lXSchritt = new JLabel( "x " + LT( "increment" ) );
	private JLabel lYSchritt = new JLabel( "y " + LT( "increment" ) );
	private JLabel lXMin = new JLabel( "x " + LT( "Minimum" ) );
	private JLabel lXMax = new JLabel( "x " + LT( "Maximum" ) );
	private JLabel lYMin = new JLabel( "y " + LT( "Minimum" ) );
	private JLabel lYMax = new JLabel( "y " + LT( "Maximum" ) );
	private JLabel lTextX = new JLabel( LT( "x-axis label" ) );
	private JLabel lTextY = new JLabel( LT( "y-axis label" ) );
	private JLabel lSchriftX = new JLabel( LT( "x-axis labeling" ) );
	private JLabel lSchriftY = new JLabel( LT( "y-axis labeling" ) );
	private JLabel lSchriftFarbe = new JLabel( LT( "Text color" ) );
	private JLabel lGitterBreite = new JLabel( LT( "Grid width" ) );
	private JLabel lGitterHoehe = new JLabel( LT( "Grid height" ) );
	private JLabel lGitterFarbe = new JLabel( LT( "Grid color" ) );

	private JPanel pAchsenFarbe = new JPanel();
	private JPanel pSchriftFarbe = new JPanel();
	private JPanel pGitterFarbe = new JPanel();

	private JTextField tXSchritt = new JTextField(10);
	private JTextField tYSchritt = new JTextField(10);
	private JTextField tXMin = new JTextField(10);
	private JTextField tXMax = new JTextField(10);
	private JTextField tYMin = new JTextField(10);
	private JTextField tYMax = new JTextField(10);
	private JTextField tTextX = new JTextField(10);
	private JTextField tTextY = new JTextField(10);
	private JTextField tGitterBreite = new JTextField(10);
	private JTextField tGitterHoehe = new JTextField(10);

	private JComboBox cPosX = new JComboBox( GraphScale.getPosXAchseDescription() );
	private JComboBox cPosY = new JComboBox( GraphScale.getPosYAchseDescription() );
	private JComboBox cSchriftX = new JComboBox( GraphScale.getSchriftXAchseDescription() );
	private JComboBox cSchriftY = new JComboBox( GraphScale.getSchriftYAchseDescription() );

	private JCheckBox cAutoSkalieren = new JCheckBox( LT( "Autoscaling" ) );
	private JCheckBox cGitterZeigen = new JCheckBox( LT( "Show grid" ) );
	private JCheckBox cIntelligentesGitter = new JCheckBox( LT( "Gentle grid" ) );
	private JCheckBox cRandwerteZeigen = new JCheckBox( LT( "Show marginal values" ) );
	private JCheckBox cScientificNotation = new JCheckBox( LT( "Scientific Notation" ) );

	private final PropertyDialogSheet parent;
	private String modelID;
	private Model model;
	
  public SkalenProperties( PropertyDialogSheet par, String scaleID)
  {
    super();
		parent = par;
		this.modelID = scaleID;
		this.model = parent.getOwner().getModel();
		setTitle(LT( "Properties of scale" ) );
		loadProperties(model);

		Container c = getContentPane();
		c.setLayout( new BorderLayout() );

		JPanel buttons = new JPanel();
		JButton b = new JButton( LT( "Cancel" ) );
		b.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
				dispose();
		}} );
		buttons.add( b );
		b = new JButton( LT( "Ok" ) );
		b.addActionListener( new ActionListener() {
			public void actionPerformed( ActionEvent e ) {
				saveProperties(model);
				dispose();
		}} );
		buttons.add( b );
		pAchsenFarbe.addMouseListener(new MouseAdapter(){public void mouseClicked(MouseEvent e){
			Color c = JColorChooser.showDialog(null, LT( "Axes color" ), pAchsenFarbe.getBackground());
			pAchsenFarbe.setBackground(c);
		}});
		pSchriftFarbe.addMouseListener(new MouseAdapter(){public void mouseClicked(MouseEvent e){
			Color c = JColorChooser.showDialog(null, LT( "Text color" ), pSchriftFarbe.getBackground());
			pSchriftFarbe.setBackground(c);
		}});
		pGitterFarbe.addMouseListener(new MouseAdapter(){public void mouseClicked(MouseEvent e){
			Color c = JColorChooser.showDialog(null, LT( "Grid color" ), pGitterFarbe.getBackground());
			pGitterFarbe.setBackground(c);
		}});


    Dimension d1 = cPosX.getPreferredSize();
    pAchsenFarbe.setPreferredSize(d1);
		
    Dimension d2 = tTextX.getPreferredSize();
		cSchriftX.setPreferredSize(d2);
		cSchriftY.setPreferredSize(d2);
		pSchriftFarbe.setPreferredSize(d2);
		
    Dimension d3 = tGitterBreite.getPreferredSize();
		pGitterFarbe.setPreferredSize(d3);
		
		JPanel pName = createSubPanel("");
		pName.setLayout ( new TableLayout ("lf", 10));
		pName.add(lName);
		pName.add(tName);
		
		tabbedPane = new JTabbedPane();
		c.add( tabbedPane, BorderLayout.CENTER );
		setupTabs();
		
		JPanel p = new JPanel( new TableLayout( "f" ) );
		p.add( buttons );
		
		c.add(pName, BorderLayout.NORTH);
		c.add( p, BorderLayout.SOUTH );
		pack();
		WindowUtilities.centerWindow( this );
  }

	private void setupTabs()
	{
		// 1.Tab zusammenf�gen (Achsen)
		JPanel pAchseAuto = new JPanel(new TableLayout("f", 10));
		JPanel p = createSubPanel(LT( "Autoscaling" ));
		p.setLayout(new TableLayout("fcf", 10));
		p.add(new JPanel());
		p.add(cAutoSkalieren);
		p.add(new JPanel());
		pAchseAuto.add(p);

		p = createSubPanel(LT( "Axes" ));
		p.setLayout(new TableLayout("lfcf", 10));
		p.add(lPosX);	p.add(new JPanel());
		p.add(cPosX);	p.add(new JPanel());
		p.add(lPosY);	p.add(new JPanel());
		p.add(cPosY);	p.add(new JPanel());
		p.add(lAchsenFarbe);	p.add(new JPanel());
		p.add(pAchsenFarbe);	p.add(new JPanel());
		pAchseAuto.add(p);
		
		//2. Tab zusammenf�gen (Skalierung)
		JPanel pAchse = new JPanel(new TableLayout("f", 10));
		p = createSubPanel(LT( "Manual scaling" ));
		p.setLayout(new TableLayout("lfcf", 10));
		p.add(lXSchritt);	p.add(new JPanel());
		p.add(tXSchritt);	p.add(new JPanel());
		p.add(lYSchritt);	p.add(new JPanel());
		p.add(tYSchritt);	p.add(new JPanel());
		p.add(lXMin);	p.add(new JPanel());
		p.add(tXMin);	p.add(new JPanel());
		p.add(lXMax);	p.add(new JPanel());
		p.add(tXMax);	p.add(new JPanel());
		p.add(lYMin);	p.add(new JPanel());
		p.add(tYMin);	p.add(new JPanel());
		p.add(lYMax);	p.add(new JPanel());
		p.add(tYMax);	p.add(new JPanel());
		pAchse.add(p);
		
		// 3.Tab zusammenf�gen (Schrift)
		JPanel pSchrift = new JPanel(new TableLayout("f", 10));
		p = createSubPanel(LT( "Labeling" ));
		p.setLayout(new TableLayout("lfcf", 10));
		p.add(lTextX);	p.add(new JPanel());
		p.add(tTextX);	p.add(new JPanel());
		p.add(lTextY);	p.add(new JPanel());
		p.add(tTextY);	p.add(new JPanel());
		p.add(lSchriftX);	p.add(new JPanel());
		p.add(cSchriftX);	p.add(new JPanel());
		p.add(lSchriftY);	p.add(new JPanel());
		p.add(cSchriftY);	p.add(new JPanel());
		p.add(lSchriftFarbe);	p.add(new JPanel());
		p.add(pSchriftFarbe);	p.add(new JPanel());
		pSchrift.add(p);
		
		// 4.Tab zusammenf�gen (Gitter)
		JPanel pGitter = new JPanel(new TableLayout("f"));
		p = createSubPanel(LT( "Grid" ));
		p.setLayout(new TableLayout("f"));

		JPanel pDummy1 = new JPanel(new TableLayout("lfcf",10));
		pDummy1.add(lGitterBreite);	pDummy1.add(new JPanel());
		pDummy1.add(tGitterBreite);	pDummy1.add(new JPanel());
		pDummy1.add(lGitterHoehe);	pDummy1.add(new JPanel());
		pDummy1.add(tGitterHoehe);	pDummy1.add(new JPanel());
		pDummy1.add(lGitterFarbe);	pDummy1.add(new JPanel());
		pDummy1.add(pGitterFarbe);	pDummy1.add(new JPanel());

		JPanel pDummy2 = new JPanel(new TableLayout("flf",10));
		pDummy2.add(new JPanel());
		pDummy2.add(cGitterZeigen);	pDummy2.add(new JPanel()); pDummy2.add(new JPanel());
		pDummy2.add(cIntelligentesGitter);	pDummy2.add(new JPanel()); pDummy2.add(new JPanel());
		pDummy2.add(cRandwerteZeigen);	pDummy2.add(new JPanel()); pDummy2.add(new JPanel());
		pDummy2.add(cScientificNotation);	pDummy2.add(new JPanel());
		
		p.add(pDummy1);
		p.add(pDummy2);
		pGitter.add(p);


		tabbedPane.addTab( LT( "Axes" ), pAchseAuto);
		tabbedPane.addTab( LT( "Scaling" ), pAchse);
		tabbedPane.addTab( LT( "Labeling" ), pSchrift);
		tabbedPane.addTab( LT( "Grid" ), pGitter);
	}

	public void loadProperties(Model model) {
		WidgetModel wm = (WidgetModel)model;
  	//Name:
		tName.setText( wm.getString( modelID + GraphScale.ATTR_NAME ) );
  	//Achsen:
		cPosX.setSelectedIndex( wm.getInt( modelID + GraphScale.ATTR_POS_XACHSE ) );
		cPosY.setSelectedIndex( wm.getInt( modelID + GraphScale.ATTR_POS_YACHSE ) );
		cSchriftX.setSelectedIndex( wm.getInt( modelID + GraphScale.ATTR_SCHRIFT_XACHSE ) );
		cSchriftY.setSelectedIndex( wm.getInt( modelID + GraphScale.ATTR_SCHRIFT_YACHSE ) );
		tXSchritt.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_X_STEP ) ) );
		tYSchritt.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_Y_STEP ) ) );
		//Achsentext:
		tTextX.setText( wm.getString( modelID + GraphScale.ATTR_TEXT_XACHSE ) );
		tTextY.setText( wm.getString( modelID + GraphScale.ATTR_TEXT_YACHSE ) );
		//Achsenendpunkte:
		tXMin.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_X_MIN ) ) );
		tXMax.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_X_MAX ) ) );
		tYMin.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_Y_MIN ) ) );
		tYMax.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_Y_MAX ) ) );
		//Farben:
		pAchsenFarbe.setBackground( wm.getColor( modelID+GraphScale.ATTR_COLOR_AXIS ) );
		pGitterFarbe.setBackground( wm.getColor( modelID+GraphScale.ATTR_COLOR_GRID ) );
		pSchriftFarbe.setBackground( wm.getColor( modelID+GraphScale.ATTR_COLOR_TEXT ) );
		//Schalter:
		cGitterZeigen.setSelected( wm.getInt( modelID + GraphScale.ATTR_GRID_ON ) == 1 );
		cIntelligentesGitter.setSelected( wm.getInt( modelID + GraphScale.ATTR_GENTLEGRID_ON ) == 1 );
		cAutoSkalieren.setSelected( wm.getInt( modelID + GraphScale.ATTR_AUTOMARGIN_ON ) == 1 );
		cRandwerteZeigen.setSelected( wm.getInt( modelID + GraphScale.ATTR_SHOWMARGINS_ON ) == 1 );
		cScientificNotation.setSelected( wm.getInt( modelID + GraphScale.ATTR_SCINOT_ON ) == 1 );
		//Gitterweite:
		tGitterBreite.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_GRID_WIDTH ) ) );
		tGitterHoehe.setText( String.valueOf( wm.getDouble( modelID + GraphScale.ATTR_GRID_HEIGHT ) ) );
	}

  public void saveProperties(Model model)
  {
		WidgetModel wm = (WidgetModel)model;

    double d;
    int i;
    wm.beginTransaction();
    //Name:
    wm.setString( modelID+GraphScale.ATTR_NAME, tName.getText() );
    //Achsen:
    wm.setInt( modelID+GraphScale.ATTR_POS_XACHSE, cPosX.getSelectedIndex() );
    wm.setInt( modelID+GraphScale.ATTR_POS_YACHSE, cPosY.getSelectedIndex() );
    wm.setInt( modelID+GraphScale.ATTR_SCHRIFT_XACHSE, cSchriftX.getSelectedIndex() );
    wm.setInt( modelID+GraphScale.ATTR_SCHRIFT_YACHSE, cSchriftY.getSelectedIndex() );
    try { d = Double.parseDouble( tXSchritt.getText() ); }
    catch( NumberFormatException e ) { d = 0.0; }
    wm.setDouble( modelID+GraphScale.ATTR_X_STEP, d );
    try { d = Double.parseDouble( tYSchritt.getText() ); }
    catch( NumberFormatException e ) { d = 0.0; }
    wm.setDouble( modelID+GraphScale.ATTR_Y_STEP, d );
    //Achsentext:
    wm.setString( modelID + GraphScale.ATTR_TEXT_XACHSE, tTextX.getText() );
    wm.setString( modelID + GraphScale.ATTR_TEXT_YACHSE, tTextY.getText() );
    //Achsenendpunkte:
    try { d = Double.parseDouble( tXMin.getText() ); }
    catch( NumberFormatException e ) { d = -100.0; }
    wm.setDouble( modelID+GraphScale.ATTR_X_MIN, d );
    try { d = Double.parseDouble( tYMin.getText() ); }
    catch( NumberFormatException e ) { d = -100.0; }
    wm.setDouble( modelID+GraphScale.ATTR_Y_MIN, d );
    try { d = Double.parseDouble( tXMax.getText() ); }
    catch( NumberFormatException e ) { d = 100.0; }
    wm.setDouble( modelID+GraphScale.ATTR_X_MAX, d );
    try { d = Double.parseDouble( tYMax.getText() ); }
    catch( NumberFormatException e ) { d = 100.0; }
    wm.setDouble( modelID+GraphScale.ATTR_Y_MAX, d );
    //Farben:
    wm.setColor( modelID+GraphScale.ATTR_COLOR_AXIS, pAchsenFarbe.getBackground() );
    wm.setColor( modelID+GraphScale.ATTR_COLOR_GRID, pGitterFarbe.getBackground() );
    wm.setColor( modelID+GraphScale.ATTR_COLOR_TEXT, pSchriftFarbe.getBackground() );
    //Schalter:
    wm.setInt( modelID+GraphScale.ATTR_GRID_ON, cGitterZeigen.isSelected()?1:0 );
    wm.setInt( modelID+GraphScale.ATTR_GENTLEGRID_ON, cIntelligentesGitter.isSelected()?1:0 );
    wm.setInt( modelID+GraphScale.ATTR_AUTOMARGIN_ON, cAutoSkalieren.isSelected()?1:0 );
    wm.setInt( modelID+GraphScale.ATTR_SHOWMARGINS_ON, cRandwerteZeigen.isSelected()?1:0 );
    wm.setInt( modelID+GraphScale.ATTR_SCINOT_ON, cScientificNotation.isSelected()?1:0 );
    //Gitterweite:
    try { d = Double.parseDouble( tGitterBreite.getText() ); }
    catch( NumberFormatException e ) { d = 1.0; }
    wm.setDouble( modelID+GraphScale.ATTR_GRID_WIDTH, d );
    try { d = Double.parseDouble( tGitterHoehe.getText() ); }
    catch( NumberFormatException e ) { d = 1.0; }
    wm.setDouble( modelID+GraphScale.ATTR_GRID_HEIGHT, d );
    wm.endTransaction();
    
		parent.loadProperties(model);  // �nderungen neu einlesen
  }

	protected final static String LT( String text ) {
		return LocalizedStrings.get( text );
	}
	
	protected JPanel createSubPanel( String text ) {
		JPanel p = new JPanel();
		p.setBorder( new TitledBorder( LT( text ) ) );
		p.setLayout( new GridBagLayout() );
		return p;
	}
}
