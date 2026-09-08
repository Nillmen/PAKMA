package de.uniwuerzburg.physik.pakma.gui.widget.plotter3d;

import java.util.*;
import java.awt.*;

/**
 * Diese Klasse repr&auml;sentiert einen 3D-Graphen
 */
public class Graph3D extends AbstractObject3D
{
	private Point3D[][] graphPoints;    // Alle 3D-Punkte des Graphen
	private Polygon3D[] graphPolygons;  // Alle Dreiecke des Graphen

	private int drawMode = Engine3D.FLAT_SHADING;  // WIREFRAME, HIDDEN_LINE_REMOVAL oder FLAT_SHADING
	private int numX;  // Anzahl der Me�werte des Graphen in X- und Y-Richtung
	private int numY;

	private final Polygon3DComparator triComp = new Polygon3DComparator();


/**
 * Konstruktor mit einem zweidimensionalen Array als Parameter
 * @param graphPoints zweidimensionales Array, das Point3D-Objekte enth&auml;lt
 */
  public Graph3D (Engine3D e, int drawMode, double[][] wertArray)
  {
		super(e);
		
		this.drawMode = drawMode;
		this.numX = wertArray.length;
		this.numY = wertArray[0].length;
		initGraph();
  }

	private void initGraph()
	{
		this.graphPoints = new Point3D[this.numX][this.numY];
		this.graphPolygons = new Polygon3D[2 * (this.numX-1) * (this.numY-1)];  // Soviele Polygons gibts im Graphen
		
		// Punkte Initialisieren
		for (int x = 0; x < this.numX; ++x){
			for (int y = 0; y < this.numY; ++y){
				this.graphPoints[x][y] = new Point3D(0, 0, 0);
			}
		}
    generatePolygons();
	}
	
/**
 * Methode zum Aktualisieren der darzustellenden Daten
 * @param wertArray zweidimensionales Array, das neue Daten enth&auml;lt
 */
	public void updateData(double[][] wertArray)
	{
		int arrayX = wertArray.length;
		int arrayY = wertArray[0].length;
		// Wenn Arraygr��e ge�ndert, Array neu anlegen
		if ((this.numX != arrayX) || (this.numY != arrayY))
		{
			this.numX = arrayX;
			this.numY = arrayY;
			initGraph();
		}

		double stepSize = Plotter3DWidget.MESH_SIZE / (this.numX-1);  // Faktor zur 3D-Koordinatenberechnung
		double widthHalf = Plotter3DWidget.MESH_SIZE / 2;
		double depthHalf = (stepSize * (this.numY-1)) / 2;

		for (int y = 0; y < this.numY; y++)  // Aus dem DatenArray 3D-Punkte erzeugen und im 3D-Array ablegen
		{
			for (int x = 0; x < this.numX; x++)
			{
				double xKor = (stepSize * x) - widthHalf;
				double yKor = (stepSize * y) - depthHalf;
				double zKor = wertArray[x][y] * stepSize;
				this.graphPoints[x][y].set(xKor, yKor, zKor);
			}
		}
	}


/**
 * Implementation der abstrakten Methode draw(Graphics, Engine3D) aus AbstractObject3D
 * @param g Ein Grafikkontext zum zeichnen des Graphen
 * @param e Instanz der 3D-Engine
 */
	public void draw(Graphics g)
	{
    // Hier malt sich jedes Polygon selbst
		Arrays.sort(graphPolygons, this.triComp);
		for (int i = 0; i < graphPolygons.length; ++i)
		{
			graphPolygons[i].transform(this.tr);
			graphPolygons[i].draw(g);
		}

	}


	// Zerlege jedes "Quadrat" aus dem PunkteArray in zwei Dreiecke,
	// damit die Eckpunkte immer in einer Ebene liegen
	private void generatePolygons()
	{
		int i = 0;  // Z�hler f�r Polygons in linearem Array
		for (int y = 0; y < this.numY - 1; ++y)
		{
			for (int x = 0; x < this.numY - 1; ++x)
			{
				Point3D[] polyPoints1 = new Point3D[3]; //rotatedPoints
				polyPoints1[0] = graphPoints[x][y];                                      // 1. Polygon erzeugen
				polyPoints1[1] = graphPoints[x+1][y];                                    // 1---2
				polyPoints1[2] = graphPoints[x+1][y+1];                                  // | \P|
				graphPolygons[i++] = new Polygon3D(this.e, this.drawMode, polyPoints1);  // +---3

				Point3D[] polyPoints2 = new Point3D[3];
				polyPoints2[0] = graphPoints[x][y];                                      // 2. Polygon erzeugen
				polyPoints2[1] = graphPoints[x+1][y+1];                                  // 1---+
				polyPoints2[2] = graphPoints[x][y+1];                                    // |P\ |
				graphPolygons[i++] = new Polygon3D(this.e, this.drawMode, polyPoints2);  // 3---2
			}
		}
	}

}
