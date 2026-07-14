"""Interactive visualizations using Plotly with dark theme support."""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import seaborn as sns


# ============================================================================
# DARK THEME CONFIGURATION FOR PLOTLY
# ============================================================================

DARK_THEME_PLOTLY = {
    "template": "plotly_dark",
    "bg_color": "#0d1117",
    "paper_color": "#0d1117",
    "plot_color": "#161b22",
    "grid_color": "#30363d",
    "text_color": "#c9d1d9",
    "accent_color": "#58a6ff",
    "success_color": "#3fb950",
    "danger_color": "#da3633",
    "warning_color": "#d29922",
}


def create_type_standings_interactive(
    plot_data: pd.DataFrame,
    type_centroids: pd.DataFrame,
    pca: object,
    output_path: str = "outputs/type_standings_interactive.html",
    dark_theme: bool = True
) -> go.Figure:
    """
    Create interactive scatter plot of Pokémon types in PCA space.
    
    Args:
        plot_data: DataFrame with PC1, PC2, primary_type, is_legendary, name columns.
        type_centroids: DataFrame with centroids and statistics per type.
        pca: Fitted PCA object for variance info.
        output_path: Path to save the HTML file.
        dark_theme: Apply dark theme if True.
    
    Returns:
        Plotly Figure object.
    """
    # Get type colors
    types = sorted(plot_data['primary_type'].unique())
    palette = sns.color_palette('husl', len(types))
    
    # Convert matplotlib colors to plotly RGB format
    type_colors = {
        t: f'rgb({int(palette[i][0]*255)},{int(palette[i][1]*255)},{int(palette[i][2]*255)})'
        for i, t in enumerate(types)
    }
    
    # Create figure
    fig = go.Figure()
    
    # ========================================================================
    # 1. ADD INDIVIDUAL POKÉMON AS BACKGROUND SCATTER POINTS
    # ========================================================================
    
    for t in types:
        mask = plot_data['primary_type'] == t
        data_type = plot_data.loc[mask]
        
        fig.add_trace(go.Scatter(
            x=data_type['PC1'],
            y=data_type['PC2'],
            mode='markers',
            name=t.capitalize(),
            marker=dict(
                size=6,
                color=type_colors[t],
                opacity=0.35,
                line=dict(width=0.5, color='rgba(200,200,200,0.2)')
            ),
            text=[
                f"<b>{name.capitalize()}</b><br>"
                f"Type: {typ.capitalize()}<br>"
                f"Legendary: {'Yes' if leg else 'No'}"
                for name, typ, leg in zip(
                    data_type['name'],
                    data_type['primary_type'],
                    data_type['is_legendary']
                )
            ],
            hovertemplate='%{text}<extra></extra>',
            legendgroup=t,
            showlegend=True
        ))
    
    # ========================================================================
    # 2. ADD TYPE CENTROIDS AS LARGER BUBBLES
    # ========================================================================
    
    for typ in types:
        row = type_centroids.loc[typ]
        leg_count = int(row['is_legendary'])
        
        hover_text = (
            f"<b>{typ.upper()}</b><br><br>"
            f"<b>Position in PCA Space:</b><br>"
            f"&nbsp;&nbsp;PC1 (Power): <b>{row['PC1_mean']:+.2f}</b><br>"
            f"&nbsp;&nbsp;PC2 (Specialization): <b>{row['PC2_mean']:+.2f}</b><br><br>"
            f"<b>Statistics:</b><br>"
            f"&nbsp;&nbsp;Pokémon Count: <b>{int(row['count'])}</b><br>"
            f"&nbsp;&nbsp;Legendary Count: <b>{leg_count}</b><br>"
            f"&nbsp;&nbsp;PC1 Spread (±): <b>{row['PC1_std']:.2f}</b><br>"
            f"&nbsp;&nbsp;PC2 Spread (±): <b>{row['PC2_std']:.2f}</b>"
        )
        
        fig.add_trace(go.Scatter(
            x=[row['PC1_mean']],
            y=[row['PC2_mean']],
            mode='markers+text',
            name=f"{typ.capitalize()} (center)",
            marker=dict(
                size=row['count'] * 2.2,
                color=type_colors[typ],
                opacity=0.85,
                line=dict(width=3, color='white')
            ),
            text=[typ.upper()[:2]],
            textposition='middle center',
            textfont=dict(size=12, color='white', family='Arial Black'),
            hovertemplate=hover_text + '<extra></extra>',
            legendgroup=typ,
            showlegend=False
        ))
    
    # ========================================================================
    # 3. UPDATE LAYOUT WITH DARK THEME
    # ========================================================================
    
    pc1_var = pca.explained_variance_ratio_[0]
    pc2_var = pca.explained_variance_ratio_[1]
    
    fig.update_layout(
        title={
            'text': (
                '<b>📌 Interactive Type Standings in PCA Space</b><br>'
                '<sub>Bubble size = # of Pokémon | Hover for details | Click legend to toggle types</sub>'
            ),
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': DARK_THEME_PLOTLY['text_color']}
        },
        xaxis=dict(
            title=(
                f"<b>PC1 ({pc1_var:.1%} variance)</b><br>"
                f"<i>← Weak Overall Power → Strong Overall Power →</i>"
            ),
            zeroline=True,
            zerolinewidth=2,
            zerolinecolor='rgba(200,200,200,0.3)',
            gridwidth=1,
            gridcolor=DARK_THEME_PLOTLY['grid_color'],
            showgrid=True,
            showline=True,
            linewidth=2,
            linecolor=DARK_THEME_PLOTLY['text_color'],
        ),
        yaxis=dict(
            title=(
                f"<b>PC2 ({pc2_var:.1%} variance)</b><br>"
                f"<i>← Tank/Defensive ↑ Speedy/Offensive →</i>"
            ),
            zeroline=True,
            zerolinewidth=2,
            zerolinecolor='rgba(200,200,200,0.3)',
            gridwidth=1,
            gridcolor=DARK_THEME_PLOTLY['grid_color'],
            showgrid=True,
            showline=True,
            linewidth=2,
            linecolor=DARK_THEME_PLOTLY['text_color'],
        ),
        hovermode='closest',
        width=1400,
        height=900,
        showlegend=True,
        legend=dict(
            x=1.01,
            y=1,
            bgcolor='rgba(13,17,23,0.9)',
            bordercolor=DARK_THEME_PLOTLY['text_color'],
            borderwidth=2,
            font=dict(size=10, color=DARK_THEME_PLOTLY['text_color']),
            title=dict(text='<b>Pokémon Types</b>', font=dict(size=12))
        ),
        plot_bgcolor=DARK_THEME_PLOTLY['plot_color'],
        paper_bgcolor=DARK_THEME_PLOTLY['paper_color'],
        margin=dict(l=100, r=260, t=140, b=100),
        font=dict(color=DARK_THEME_PLOTLY['text_color'], family='Arial')
    )
    
    # ========================================================================
    # 4. ADD QUADRANT ANNOTATIONS
    # ========================================================================
    
    quadrant_data = [
        {
            'x': 2.5, 'y': 2.5,
            'text': '<b>Powerhouses</b><br>Speed Focused',
            'color': DARK_THEME_PLOTLY['success_color']
        },
        {
            'x': -2.5, 'y': 2.5,
            'text': '<b>Underdogs</b><br>Speed Focused',
            'color': DARK_THEME_PLOTLY['accent_color']
        },
        {
            'x': -2.5, 'y': -2.5,
            'text': '<b>Underdogs</b><br>Tank Focused',
            'color': DARK_THEME_PLOTLY['warning_color']
        },
        {
            'x': 2.5, 'y': -2.5,
            'text': '<b>Powerhouses</b><br>Tank Focused',
            'color': DARK_THEME_PLOTLY['danger_color']
        }
    ]
    
    annotations = [
        dict(
            x=data['x'], y=data['y'],
            text=data['text'],
            showarrow=False,
            bgcolor=f"rgba(200,200,200,0.05)",
            bordercolor=data['color'],
            borderwidth=2,
            borderpad=15,
            font=dict(size=12, color=data['color'], family='Arial Black'),
            xanchor='center',
            yanchor='middle'
        )
        for data in quadrant_data
    ]
    
    fig.update_layout(annotations=annotations)
    
    # Save to HTML
    pio.write_html(fig, output_path)
    print(f"\n✓ Saved interactive visualization: {output_path}")
    
    return fig


def create_3d_pca_interactive(
    pc_scores: pd.DataFrame,
    metadata: pd.DataFrame,
    pca: object,
    output_path: str = "outputs/pca_3d_interactive.html",
    dark_theme: bool = True
) -> go.Figure:
    """
    Create interactive 3D scatter plot of Pokémon in PCA space.
    
    Args:
        pc_scores: DataFrame with PC1, PC2, PC3 columns.
        metadata: DataFrame with primary_type, is_legendary, name columns.
        pca: Fitted PCA object for variance info.
        output_path: Path to save the HTML file.
        dark_theme: Apply dark theme if True.
    
    Returns:
        Plotly Figure object.
    """
    # Combine data
    plot_data = pd.concat([pc_scores[['PC1', 'PC2', 'PC3']], metadata], axis=1)
    
    # Get type colors (handle NaN values)
    types = sorted([t for t in plot_data['primary_type'].unique() if pd.notna(t)])
    palette = sns.color_palette('husl', len(types))
    type_colors = {
        t: f'rgb({int(palette[i][0]*255)},{int(palette[i][1]*255)},{int(palette[i][2]*255)})'
        for i, t in enumerate(types)
    }
    
    # Create figure
    fig = go.Figure()
    
    # Add traces for each type
    for t in types:
        mask = plot_data['primary_type'] == t
        data_type = plot_data.loc[mask]
        
        fig.add_trace(go.Scatter3d(
            x=data_type['PC1'],
            y=data_type['PC2'],
            z=data_type['PC3'],
            mode='markers',
            name=t.capitalize(),
            marker=dict(
                size=4,
                color=type_colors[t],
                opacity=0.7,
                line=dict(width=0.5, color='rgba(200,200,200,0.3)')
            ),
            text=[
                f"<b>{name.capitalize()}</b><br>"
                f"Type: {typ.capitalize()}<br>"
                f"Legendary: {'Yes' if leg else 'No'}"
                for name, typ, leg in zip(
                    data_type['name'],
                    data_type['primary_type'],
                    data_type['is_legendary']
                )
            ],
            hovertemplate='%{text}<extra></extra>',
            legendgroup=t,
            showlegend=True
        ))
    
    # Update layout
    pc1_var = pca.explained_variance_ratio_[0]
    pc2_var = pca.explained_variance_ratio_[1]
    pc3_var = pca.explained_variance_ratio_[2]
    
    fig.update_layout(
        title={
            'text': (
                '<b>🎯 3D PCA Space: Pokémon Type Analysis</b><br>'
                '<sub>Drag to rotate | Scroll to zoom | Click legend to toggle types</sub>'
            ),
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 18, 'color': DARK_THEME_PLOTLY['text_color']}
        },
        scene=dict(
            xaxis=dict(
                title=f"<b>PC1 ({pc1_var:.1%})</b><br>Overall Power",
                backgroundcolor=DARK_THEME_PLOTLY['plot_color'],
                gridcolor=DARK_THEME_PLOTLY['grid_color'],
                showbackground=True,
                zerolinecolor=DARK_THEME_PLOTLY['text_color'],
            ),
            yaxis=dict(
                title=f"<b>PC2 ({pc2_var:.1%})</b><br>Speed vs Bulk",
                backgroundcolor=DARK_THEME_PLOTLY['plot_color'],
                gridcolor=DARK_THEME_PLOTLY['grid_color'],
                showbackground=True,
                zerolinecolor=DARK_THEME_PLOTLY['text_color'],
            ),
            zaxis=dict(
                title=f"<b>PC3 ({pc3_var:.1%})</b><br>Physical vs Special",
                backgroundcolor=DARK_THEME_PLOTLY['plot_color'],
                gridcolor=DARK_THEME_PLOTLY['grid_color'],
                showbackground=True,
                zerolinecolor=DARK_THEME_PLOTLY['text_color'],
            ),
            camera=dict(
                eye=dict(x=1.5, y=1.5, z=1.3)
            )
        ),
        width=1400,
        height=900,
        showlegend=True,
        legend=dict(
            x=1.01,
            y=1,
            bgcolor='rgba(13,17,23,0.9)',
            bordercolor=DARK_THEME_PLOTLY['text_color'],
            borderwidth=2,
            font=dict(size=10, color=DARK_THEME_PLOTLY['text_color']),
            title=dict(text='<b>Pokémon Types</b>', font=dict(size=12))
        ),
        paper_bgcolor=DARK_THEME_PLOTLY['paper_color'],
        margin=dict(l=0, r=260, t=140, b=100),
        font=dict(color=DARK_THEME_PLOTLY['text_color'], family='Arial')
    )
    
    # Save to HTML
    pio.write_html(fig, output_path)
    print(f"✓ Saved 3D interactive visualization: {output_path}")
    
    return fig
