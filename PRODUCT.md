# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

WFEO judges and the project team evaluating a working engineering demo. The user confirmed this focus.

## Product Purpose

Run building energy and EV charging scenarios, inspect energy flows, and compare control policies with visible assumptions.

## Operating Context

A Next.js/React dashboard runs locally or on Vercel and connects through a same-origin proxy to FastAPI and the Python engine. The hosted API runs on Render, saves synthetic run records in Neon Postgres and permits only published scenarios. A Hugging Face static Space mirrors the Vercel dashboard; it supplies no separate compute.

## Capabilities and Constraints

Three synthetic buildings share a capacity-constrained electrical bus, solar generation, stationary storage and EV charging. Measured datasets come from independent sites and are not a measured campus. The model is lossless network accounting, not AC power flow. Forecast-driven and perfect-information results must be labelled separately. Results include regressions and increased imports when more vehicles receive energy.

## Brand Commitments

Grid Accord. Clear English and explicit engineering units.

## Evidence on Hand

Versioned dataset provenance, audit reports, baseline, shared-network, optimisation, forecasting and rolling-control reports live in data/reports and docs. No real campus deployment is established.

## Product Principles

- Make scenarios and assumptions inspectable.
- Show service outcomes alongside grid energy.
- Preserve unfavourable results and distinguish measured inputs from synthetic scenarios.
- Keep energy modelling in the engine behind the backend API.
